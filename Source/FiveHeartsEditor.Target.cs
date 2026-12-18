using UnrealBuildTool;

public class FiveHeartsEditorTarget : TargetRules
{
	public FiveHeartsEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("FiveHearts");
	}
}
