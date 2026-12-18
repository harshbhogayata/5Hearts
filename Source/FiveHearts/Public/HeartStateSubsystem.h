#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "HeartStateSubsystem.generated.h"

/** The five Hearts, one per world. */
UENUM(BlueprintType)
enum class EHeart : uint8
{
	Jaladhi   UMETA(DisplayName = "Jaladhi (ocean)"),
	Marudhara UMETA(DisplayName = "Marudhara (desert)"),
	Aranya    UMETA(DisplayName = "Aranya (jungle)"),
	Himavat   UMETA(DisplayName = "Himavat (mountains)"),
	Mahanagar UMETA(DisplayName = "Mahanagar (city)")
};

/** How one Heart feels about the player. Both values run from 0 to 100. */
USTRUCT(BlueprintType)
struct FHeartBond
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Five Hearts")
	int32 Trust = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Five Hearts")
	int32 Fear = 0;
};

/** One choice the player made, kept so later chapters and parts can read it. */
USTRUCT(BlueprintType)
struct FChoiceRecord
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Five Hearts")
	FName ChoiceId;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Five Hearts")
	FName Option;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Five Hearts")
	int32 Chapter = 0;
};

/**
 * Holds the Hearts' Trust and Fear and the log of every choice for the current playthrough.
 * Lives as long as the game runs, across level changes. Saving and loading come later.
 */
UCLASS()
class FIVEHEARTS_API UHeartStateSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	/** Change a Heart's Trust and Fear by the given amounts, kept between 0 and 100. */
	UFUNCTION(BlueprintCallable, Category = "Five Hearts")
	void AdjustHeart(EHeart Heart, int32 TrustDelta, int32 FearDelta);

	UFUNCTION(BlueprintPure, Category = "Five Hearts")
	FHeartBond GetHeart(EHeart Heart) const;

	/** Log a choice, for example ChoiceId "ch01_well", Option "share_water". */
	UFUNCTION(BlueprintCallable, Category = "Five Hearts")
	void RecordChoice(FName ChoiceId, FName Option, int32 Chapter);

	/** The option picked for a choice, or None if the player never reached it. */
	UFUNCTION(BlueprintPure, Category = "Five Hearts")
	FName GetChoice(FName ChoiceId) const;

	UFUNCTION(BlueprintPure, Category = "Five Hearts")
	TArray<FChoiceRecord> GetAllChoices() const { return Choices; }

	/** Clear everything for a new playthrough. */
	UFUNCTION(BlueprintCallable, Category = "Five Hearts")
	void ResetForNewGame();

private:
	UPROPERTY()
	TMap<EHeart, FHeartBond> Hearts;

	UPROPERTY()
	TArray<FChoiceRecord> Choices;
};
