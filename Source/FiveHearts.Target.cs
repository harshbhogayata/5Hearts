using UnrealBuildTool;

public class FiveHeartsTarget : TargetRules
{
	public FiveHeartsTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("FiveHearts");
	}
}
