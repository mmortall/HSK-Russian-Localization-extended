
using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using System.IO;
using System.Linq;
using System.Text.Json;
using HarmonyLib;
using RimWorld;
using Verse;
using Verse.AI;

namespace LocalHskRussian;

public sealed class CompatibilityMod : Mod
{
    private static RepairRules rules;
    private static LateString[] lateStrings;
    private static KeyedCorrection[] keyedCorrections;
    private static ExistingRuleCorrection[] existingRuleCorrections;
    private static DefCorrection[] defCorrections;

    public CompatibilityMod(ModContentPack content) : base(content)
    {
        string path = Path.Combine(content.RootDir, "Compatibility", "DefInjectionRepairs.json");
        rules = JsonSerializer.Deserialize<RepairRules>(File.ReadAllText(path))
            ?? throw new InvalidDataException("Local HSK Russian compatibility data is empty.");

        lateStrings = JsonSerializer.Deserialize<LateString[]>(
            File.ReadAllText(Path.Combine(content.RootDir, "Compatibility", "LateStrings.json")))
            ?? throw new InvalidDataException("Local HSK Russian late translations are empty.");

        keyedCorrections = JsonSerializer.Deserialize<KeyedCorrection[]>(
            File.ReadAllText(Path.Combine(content.RootDir, "Compatibility", "KeyedCorrections.json")))
            ?? throw new InvalidDataException("Local HSK Russian keyed corrections are empty.");

        existingRuleCorrections = JsonSerializer.Deserialize<ExistingRuleCorrection[]>(
            File.ReadAllText(Path.Combine(content.RootDir, "Compatibility", "ExistingRuleCorrections.json")))
            ?? throw new InvalidDataException("Local HSK Russian rule corrections are empty.");

        defCorrections = JsonSerializer.Deserialize<DefCorrection[]>(
            File.ReadAllText(Path.Combine(content.RootDir, "Compatibility", "DefCorrections.json")))
            ?? throw new InvalidDataException("HSK Russian definition corrections are empty.");

        var harmony = new Harmony("local.hsk.russian.supplement.def-injections");
        harmony.Patch(
            AccessTools.Method(typeof(LoadedLanguage), nameof(LoadedLanguage.InjectIntoData_BeforeImpliedDefs)),
            prefix: new HarmonyMethod(typeof(CompatibilityMod), nameof(RepairExistingRules)));
        harmony.Patch(
            AccessTools.Method(typeof(LoadedLanguage), nameof(LoadedLanguage.InjectIntoData_AfterImpliedDefs)),
            prefix: new HarmonyMethod(typeof(CompatibilityMod), nameof(RepairAfterImpliedDefs)));

        PatchJobReport(harmony, "SK.JobDriver_RefuelBurner", nameof(TranslateRefuelBurnerReport));
        PatchJobReport(harmony, "SeedsPlease.JobDriver_PlantSowWithSeeds", nameof(TranslateSowingReport));
    }

    private static void PatchJobReport(Harmony harmony, string driverName, string postfix)
    {
        var driver = AccessTools.TypeByName(driverName);
        var report = driver == null
            ? null
            : AccessTools.DeclaredMethod(driver, nameof(JobDriver.GetReport), Type.EmptyTypes);
        if (report?.ReturnType == typeof(string))
        {
            harmony.Patch(report, postfix: new HarmonyMethod(typeof(CompatibilityMod), postfix));
        }
    }

    private static void TranslateSowingReport(JobDriver __instance, ref string __result)
    {
        if (LanguageDatabase.activeLanguage?.FriendlyNameEnglish == "Russian / Русский" &&
            __instance.job != null && __instance.job.plantDefToSow == null &&
            __result == JobDefOf.Sow.reportString.Replace("TargetA", "area"))
        {
            __result = "LocalHsk.SeedsPlease.SowArea".Translate();
        }
    }

    private static void TranslateRefuelBurnerReport(JobDriver __instance, ref string __result)
    {
        if (LanguageDatabase.activeLanguage?.FriendlyNameEnglish != "Russian / Русский")
        {
            return;
        }

        string burner = __instance.job?.GetTarget(TargetIndex.B).Thing?.Label;
        if (string.IsNullOrEmpty(burner))
        {
            return;
        }

        string fuel = __instance.pawn?.carryTracker?.CarriedThing?.Label;
        if (fuel == null && __result == $"Gathering fuel for {burner}")
        {
            __result = "LocalHsk.RefuelBurner.GatherFuel".Translate(burner);
        }
        else if (fuel != null && __result == $"Carry {fuel} to {burner}")
        {
            __result = "LocalHsk.RefuelBurner.CarryFuel".Translate(fuel, burner);
        }
    }

    private static void RepairExistingRules(LoadedLanguage __instance)
    {
        if (__instance.FriendlyNameEnglish != "Russian / Русский")
        {
            return;
        }

        __instance.LoadData();
        int correctedDefinitions = 0;
        foreach (DefCorrection correction in defCorrections)
        {
            if (correction.RequiredMod != null && !ModsConfig.IsActive(correction.RequiredMod))
                continue;

            var package = __instance.defInjections.FirstOrDefault(item => item.defType.FullName == correction.Type);
            if (package != null &&
                package.injections.TryGetValue(correction.Path, out var entry) &&
                !entry.injected && entry.fileSource == correction.File &&
                entry.injection == NormalizeTranslation(correction.Previous))
            {
                entry.injection = NormalizeTranslation(correction.Russian);
                correctedDefinitions++;
            }
        }
        Log.Message($"[Local HSK Russian] Applied {correctedDefinitions} guarded definition corrections.");
        foreach (ExistingRuleCorrection correction in existingRuleCorrections)
        {
            var package = __instance.defInjections.FirstOrDefault(item => item.defType.FullName == correction.Type);
            if (package == null ||
                !package.injections.TryGetValue(correction.Path, out var entry) ||
                entry.fileSource != correction.File ||
                entry.fullListInjection == null)
            {
                continue;
            }

            int index = entry.fullListInjection.IndexOf(correction.Previous);
            if (index >= 0)
            {
                entry.fullListInjection[index] = correction.Russian;
            }
        }
    }

    // XML translation loading unescapes line breaks before these guards run.
    private static string NormalizeTranslation(string value) =>
        value?.Replace("\\n", "\n");

    private sealed record DefCorrection(string Type, string Path, string File, string Previous, string Russian, string RequiredMod = null);

    private sealed record ExistingRuleCorrection(string Type, string Path, string File, string Previous, string Russian);

    private static void RepairAfterImpliedDefs(LoadedLanguage __instance)
    {
        if (__instance.FriendlyNameEnglish != "Russian / Русский")
        {
            return;
        }

        // Implied defs, including recipes, must exist before testing stale bindings.
        __instance.LoadData();
        int correctedKeys = 0;
        foreach (KeyedCorrection correction in keyedCorrections)
        {
            if (__instance.keyedReplacements.TryGetValue(correction.Key, out var item) &&
                item.value == NormalizeTranslation(correction.Previous) &&
                item.fileSourceFullPath.EndsWith(correction.ArchiveSuffix, StringComparison.Ordinal))
            {
                item.value = NormalizeTranslation(correction.Russian);
                correctedKeys++;
            }
        }
        Log.Message($"[Local HSK Russian] Applied {correctedKeys} guarded keyed corrections.");
        var packages = __instance.defInjections.ToDictionary(package => package.defType.FullName);
        int inactive = 0;
        foreach (InactiveBinding rule in rules.Inactive)
        {
            if (!TryResolve(packages, rule, out var package, out var entry))
            {
                continue;
            }

            string path = entry.normalizedPath ?? entry.path;
            string name = path.Split('.')[0];
            name = BackCompatibility.BackCompatibleDefName(package.defType, name, forDefInjections: true);
            if (name == rule.DefName &&
                GenDefDatabase.GetDefSilentFail(package.defType, name, specialCaseForSoundDefs: false) == null)
            {
                package.injections.Remove(rule.Path);
                inactive++;
            }
        }

        int duplicates = 0;
        foreach (DuplicateBinding rule in rules.Duplicates)
        {
            if (!TryResolve(packages, rule, out var package, out var entry))
            {
                continue;
            }

            if (package.injections.TryGetValue(rule.AppliedAlias, out var alias) &&
                alias.injected &&
                !alias.isPlaceholder &&
                alias.normalizedPath == entry.normalizedPath &&
                alias.normalizedPath == rule.FieldPath)
            {
                package.injections.Remove(rule.Path);
                duplicates++;
            }
        }

        int obsolete = 0;
        foreach (Binding rule in rules.ObsoleteFields)
        {
            if (TryResolve(packages, rule, out var package, out var entry) &&
                !HasTranslatableField(package.defType, entry))
            {
                package.injections.Remove(rule.Path);
                obsolete++;
            }
        }

        Log.Message($"[Local HSK Russian] Inactive bindings skipped: {inactive}. Duplicate paths removed: {duplicates}. Removed obsolete fields: {obsolete}.");
        // This runs in the language callback, after startup callbacks have been queued.
        LongEventHandler.ExecuteWhenFinished(ApplyLateTranslations);
    }




    private static void ApplyLateTranslations()
    {
        if (LanguageDatabase.activeLanguage.FriendlyNameEnglish != "Russian / Русский")
        {
            return;
        }

        int applied = 0;
        foreach (LateString entry in lateStrings)
        {
            var defType = GenTypes.GetTypeInAnyAssembly(entry.Type);
            if (defType == null)
            {
                continue;
            }

            object target = GenDefDatabase.GetDefSilentFail(defType, entry.Name, specialCaseForSoundDefs: false);
            string[] segments = entry.Path.Split('.');
            foreach (string segment in segments.Take(segments.Length - 1))
            {
                target = target is IList list && int.TryParse(segment, out int index) && index >= 0 && index < list.Count
                    ? list[index]
                    : target?.GetType().GetField(segment, DefInjectionPackage.FieldBindingFlags)?.GetValue(target);
            }

            var field = target?.GetType().GetField(segments[^1], DefInjectionPackage.FieldBindingFlags);
            if (field?.FieldType == typeof(string) && (string)field.GetValue(target) == entry.English)
            {
                field.SetValue(target, entry.Russian);
                applied++;
            }
        }

        TranslateGeneratedDefinitions();
        if (applied > 0)
        {
            RimWorld.GenLabel.ClearCache();
        }

        Log.Message($"[Local HSK Russian] Translated {applied} late definition fields.");
    }


    private static void TranslateGeneratedDefinitions()
    {
        const string frameDescription = "Terrain building in progress.";
        int frames = 0;
        foreach (ThingDef def in DefDatabase<ThingDef>.AllDefsListForReading)
        {
            if (def.IsFrame && def.entityDefToBuild is TerrainDef && def.description == frameDescription)
            {
                def.description = "LocalHsk.GeneratedTerrainFrame".Translate();
                frames++;
            }
        }

        const string categoryPrefix = "Key bindings for the \"";
        const string categorySuffix = "\" section of the Architect menu";
        int categories = 0;
        foreach (KeyBindingCategoryDef def in DefDatabase<KeyBindingCategoryDef>.AllDefsListForReading)
        {
            if (def.defName.StartsWith("Architect_", StringComparison.Ordinal) &&
                def.description?.StartsWith(categoryPrefix, StringComparison.Ordinal) == true &&
                def.description.EndsWith(categorySuffix, StringComparison.Ordinal))
            {
                string category = def.description[categoryPrefix.Length..^categorySuffix.Length];
                def.description = "LocalHsk.GeneratedArchitectKeyBindings".Translate(category);
                categories++;
            }
        }

        const string ammoPrefix = "Generic Loadout ammo for ";
        const string ammoSuffix = ". Intended for generic collection of ammo for given gun.";
        const string ammoLabelPrefix = "Любые боеприпасы для ";
        var ammoDefType = GenTypes.GetTypeInAnyAssembly("CombatExtended.LoadoutGenericDef");
        int ammoDescriptions = 0;
        int ammoLabels = 0;
        if (ammoDefType != null)
        {
            foreach (Def def in GenDefDatabase.GetAllDefsInDatabaseForDef(ammoDefType))
            {
                if (!def.defName.StartsWith("GenericAmmo-", StringComparison.Ordinal))
                {
                    continue;
                }

                if (def.description?.StartsWith(ammoPrefix, StringComparison.Ordinal) == true &&
                    def.description.EndsWith(ammoSuffix, StringComparison.Ordinal))
                {
                    string weapon = def.description[ammoPrefix.Length..^ammoSuffix.Length];
                    def.description = "LocalHsk.GeneratedAmmoDescription".Translate(weapon);
                    ammoDescriptions++;
                }
                if (def.label?.StartsWith(ammoLabelPrefix, StringComparison.Ordinal) == true)
                {
                    def.label = "LocalHsk.GeneratedAmmoLabel".Translate(def.label[ammoLabelPrefix.Length..]);
                    ammoLabels++;
                }
            }
        }

        Log.Message($"[Local HSK Russian] Translated generated definitions: {frames} terrain frames, {categories} key binding categories, {ammoDescriptions} ammo descriptions, {ammoLabels} ammo labels.");
    }

    private static bool HasTranslatableField(Type defType, DefInjectionPackage.DefInjection entry)
    {
        string path = entry.path;
        if (TKeySystem.TryGetNormalizedPath(path, out string normalizedPath))
        {
            path = normalizedPath;
        }

        string[] parts = path.Split('.');
        object target = GenDefDatabase.GetDefSilentFail(defType, parts[0], specialCaseForSoundDefs: false);
        for (int i = 1; i < parts.Length && target != null; i++)
        {
            string part = parts[i];
            bool last = i == parts.Length - 1;
            var field = target.GetType().GetField(part, DefInjectionPackage.FieldBindingFlags);
            if (field != null)
            {
                if (field.IsDefined(typeof(NoTranslateAttribute), true) ||
                    field.IsDefined(typeof(UnsavedAttribute), true))
                {
                    return false;
                }

                if (last)
                {
                    return entry.IsFullListInjection
                        ? field.FieldType == typeof(List<string>) &&
                            field.IsDefined(typeof(TranslationCanChangeCountAttribute), true)
                        : field.FieldType == typeof(string);
                }

                target = field.GetValue(target);
                continue;
            }

            if (target is not IList list)
            {
                return false;
            }

            if (!int.TryParse(part, out int index))
            {
                int occurrence = -1;
                int separator = part.LastIndexOf('-');
                if (separator > 0 && int.TryParse(part[(separator + 1)..], out int explicitOccurrence))
                {
                    occurrence = explicitOccurrence;
                    part = part[..separator];
                }

                try
                {
                    index = TranslationHandleUtility.GetElementIndexByHandle(list, part, occurrence);
                }
                catch (InvalidOperationException)
                {
                    return false;
                }
            }

            if (index < 0 || index >= list.Count)
            {
                return false;
            }

            if (last)
            {
                PropertyInfo item = target.GetType().GetProperty("Item");
                return !entry.IsFullListInjection && item?.PropertyType == typeof(string);
            }

            target = list[index];
        }

        return false;
    }

    private static bool TryResolve(
        Dictionary<string, DefInjectionPackage> packages, Binding rule,
        out DefInjectionPackage package, out DefInjectionPackage.DefInjection entry)
    {
        entry = null;
        return packages.TryGetValue(rule.Type, out package) &&
            package.injections.TryGetValue(rule.Path, out entry) &&
            !entry.injected &&
            entry.fileSource == rule.File;
    }


    private sealed class KeyedCorrection
    {
        public string Key { get; set; }
        public string Previous { get; set; }
        public string Russian { get; set; }
        public string ArchiveSuffix { get; set; }
    }

    private sealed class LateString
    {
        public string Type { get; set; }
        public string Name { get; set; }
        public string Path { get; set; }
        public string English { get; set; }
        public string Russian { get; set; }
    }

    private sealed class RepairRules
    {
        public InactiveBinding[] Inactive { get; set; }
        public DuplicateBinding[] Duplicates { get; set; }
        public Binding[] ObsoleteFields { get; set; }
    }

    private class Binding
    {
        public string Type { get; set; }
        public string Path { get; set; }
        public string File { get; set; }
    }

    private sealed class InactiveBinding : Binding
    {
        public string DefName { get; set; }
    }

    private sealed class DuplicateBinding : Binding
    {
        public string AppliedAlias { get; set; }
        public string FieldPath { get; set; }
    }
}
