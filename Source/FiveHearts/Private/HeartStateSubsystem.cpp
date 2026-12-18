#include "HeartStateSubsystem.h"

void UHeartStateSubsystem::AdjustHeart(EHeart Heart, int32 TrustDelta, int32 FearDelta)
{
	FHeartBond& Bond = Hearts.FindOrAdd(Heart);
	Bond.Trust = FMath::Clamp(Bond.Trust + TrustDelta, 0, 100);
	Bond.Fear = FMath::Clamp(Bond.Fear + FearDelta, 0, 100);
}

FHeartBond UHeartStateSubsystem::GetHeart(EHeart Heart) const
{
	if (const FHeartBond* Bond = Hearts.Find(Heart))
	{
		return *Bond;
	}
	return FHeartBond();
}

void UHeartStateSubsystem::RecordChoice(FName ChoiceId, FName Option, int32 Chapter)
{
	// A replayed scene overwrites the earlier answer instead of logging it twice.
	for (FChoiceRecord& Existing : Choices)
	{
		if (Existing.ChoiceId == ChoiceId)
		{
			Existing.Option = Option;
			Existing.Chapter = Chapter;
			return;
		}
	}

	FChoiceRecord Record;
	Record.ChoiceId = ChoiceId;
	Record.Option = Option;
	Record.Chapter = Chapter;
	Choices.Add(Record);
}

FName UHeartStateSubsystem::GetChoice(FName ChoiceId) const
{
	for (const FChoiceRecord& Record : Choices)
	{
		if (Record.ChoiceId == ChoiceId)
		{
			return Record.Option;
		}
	}
	return NAME_None;
}

void UHeartStateSubsystem::ResetForNewGame()
{
	Hearts.Reset();
	Choices.Reset();
}
