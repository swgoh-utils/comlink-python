# coding=utf-8
# GENERATED from the Comlink OpenAPI spec 0.41.1 by .github/scripts/gen_types.py. Do not edit: rerun the generator.
"""Response shapes as ``TypedDict``s, keyed exactly as Comlink sends them.

These describe the dictionaries the clients already return; they add no runtime cost and no dependency.
They hold for the default ``enums=False``: with ``enums=True`` Comlink sends each ``enum`` value's name
as a string instead, and the clients' return type is ``dict[str, Any]``.

A value marked ``int64`` is a 64-bit integer that Comlink sends as a string. A nullable value is one
Comlink sends as ``null`` when it is unset.

* ``/player``              -> :class:`PlayerProfile`
* ``/playerArena``         -> :class:`PlayerArenaProfile`
* ``/guild``               -> :class:`Guild`
* ``/getGuilds``           -> :class:`GuildSearchResults`
* ``/getLeaderboard``      -> :class:`LeaderboardResponse`
* ``/getGuildLeaderboard`` -> :class:`GuildLeaderboardResponse`
* ``/getEvents``           -> :class:`Events`
* ``/metadata``            -> :class:`GameMetadata`
* ``/data``                -> :class:`GameData`
* ``/getSegmentedContent`` -> :class:`SegmentedContentResponse`
"""

from __future__ import annotations

from typing import TypedDict

__all__ = [
    "Ability",
    "AbilityAIParams",
    "AbilityDecisionNode",
    "AbilityDecisionResult",
    "AbilityDecisionTree",
    "AbilityModifierData",
    "AbilityReference",
    "AbilitySynergy",
    "AbilityTier",
    "ActionLink",
    "AdditionalItemModifier",
    "ArtifactDefinition",
    "ArtifactTierDefinition",
    "BannerIncrement",
    "BattleCondition",
    "BattleDetails",
    "BattleEnvironment",
    "BattleUnitAbilityState",
    "BattleUnitState",
    "BucketItem",
    "CachedRaidRewards",
    "CalendarCategoryDefinition",
    "CalendarExpiry",
    "CalendarVisuals",
    "Campaign",
    "CampaignCinematic",
    "CampaignElementIdentifier",
    "CampaignMap",
    "CampaignMissionEnemyPreview",
    "CampaignNode",
    "CampaignNodeDifficultyGroup",
    "CampaignNodeEncounter",
    "CampaignNodeMission",
    "CantinaCharacterDialog",
    "Category",
    "Challenge",
    "ChallengeStyle",
    "ChallengeTask",
    "CharacterDialog",
    "CharacterQuestLine",
    "CinematicTrigger",
    "ClientCacheEntry",
    "ClientQualityData",
    "ColiseumBossDefinition",
    "ColiseumBossRewardTableDefinition",
    "ColiseumBossSchedule",
    "ColiseumDefinition",
    "ConditionalBucket",
    "ConfigEntry",
    "ConquestDefinition",
    "ConquestDifficulty",
    "ConquestMission",
    "ConquestNode",
    "ConquestPurchasePassMiscTextEntry",
    "ConquestSector",
    "ConquestVisibility",
    "ConsumableDefinition",
    "ConsumableDetails",
    "ConsumableTierDefinition",
    "ConsumableType",
    "ContentSegment",
    "ContentSegmentFile",
    "ContextualMessage",
    "ContextualMessageGroup",
    "ContextualStoreItem",
    "ConversionItem",
    "ConversionItemPrioritized",
    "ConversionSet",
    "Cooldown",
    "CraftingMaterialDef",
    "CrewMember",
    "CurrencyItem",
    "DailyActionCap",
    "DailyLoginRewardDefinition",
    "Datacron",
    "DatacronAffix",
    "DatacronAffixTemplate",
    "DatacronAffixTemplateSet",
    "DatacronBattleStat",
    "DatacronHelpEntry",
    "DatacronSet",
    "DatacronSetMaterial",
    "DatacronSetTier",
    "DatacronTemplate",
    "DatacronTemplateTier",
    "DynamicDescription",
    "DynamicDescriptionTextColumn",
    "EADPParameters",
    "Effect",
    "EffectReference",
    "EffectTag",
    "EffectTagCriteria",
    "EffectTarget",
    "EffectTargetCategory",
    "EffectTargetCategoryCriteria",
    "EnergyRewardDefinition",
    "EnergyRewardInstance",
    "EntryCategoryAllowed",
    "Environment",
    "EnvironmentCollection",
    "EpisodeDefinition",
    "EquipmentDef",
    "EquipmentSlot",
    "EraArenaDefinition",
    "EraArenaPlayerProfile",
    "EraArenaPointStructure",
    "EraDefinition",
    "EraLevelDefinition",
    "EraUnitStatGroupStatus",
    "EraUnitStatus",
    "EventBonus",
    "EventSampling",
    "Events",
    "Feat",
    "ForcedPlayerSquad",
    "GalacticBundle",
    "GalacticBundleMainElement",
    "GalacticBundleMainElementPage",
    "GalacticBundleTab",
    "GameData",
    "GameEvent",
    "GameEventInstance",
    "GameMetadata",
    "GraduatingTerritoryReward",
    "Guild",
    "GuildBannerColorDef",
    "GuildBannerDef",
    "GuildBannerLogoDef",
    "GuildEventTracker",
    "GuildExchangeItem",
    "GuildInventory",
    "GuildInviteStatus",
    "GuildLeaderboard",
    "GuildLeaderboardId",
    "GuildLeaderboardResponse",
    "GuildMember",
    "GuildMemberContribution",
    "GuildProfile",
    "GuildProgress",
    "GuildRaid",
    "GuildRaidConfig",
    "GuildRaidGlobalConfig",
    "GuildRaidLaunchConfig",
    "GuildRaidLockout",
    "GuildRaidPointsSummary",
    "GuildRaidProgress",
    "GuildRaidResult",
    "GuildRaidRosterRefresh",
    "GuildRaidSim",
    "GuildRaidStatus",
    "GuildSearchResults",
    "GuildStat",
    "HelpEntry",
    "HelpTile",
    "LeaderboardData",
    "LeaderboardGuild",
    "LeaderboardPlayer",
    "LeaderboardResponse",
    "LeaderboardStatus",
    "LeagueDivisionRewardPreview",
    "LightspeedTokenDefinition",
    "LinkedStoreItem",
    "LoanedEraUnitStatus",
    "LoanedUnitEraDefinition",
    "LookupActionLink",
    "LookupMission",
    "MandatoryDatacron",
    "MandatoryRosterUnit",
    "MessageContextData",
    "MessageDialog",
    "MissionGrantedAbility",
    "ModRecommendation",
    "ModRecommendationPrimaryStat",
    "ModRecommendationSetBonus",
    "ModifierItem",
    "ModifierLocation",
    "MysteryBoxDefinition",
    "MysteryStatModDefinition",
    "OverchargeConfig",
    "OverchargeDefinition",
    "OverchargePointMissionLookupItem",
    "OverchargeRecommendation",
    "OverchargeStatGroup",
    "OverchargeStatGroupTier",
    "PersistentVfx",
    "PersistentVfxReference",
    "PlayerArenaProfile",
    "PlayerPortrait",
    "PlayerPortraitDefinition",
    "PlayerProfile",
    "PlayerProfileStat",
    "PlayerPvpProfile",
    "PlayerRankStatus",
    "PlayerRating",
    "PlayerSkillRating",
    "PlayerTitle",
    "PlayerTitleDefinition",
    "PointAtElement",
    "Position",
    "PowerUpBundle",
    "QuestBlockDefinition",
    "QuestPreview",
    "RaidAbilityOverride",
    "RaidBlackboardPointSource",
    "RaidMember",
    "RaidModifier",
    "RaidPointsStructure",
    "RankRewardPreview",
    "Recipe",
    "RecommendedSquad",
    "Relic",
    "RelicDefinition",
    "RelicTierDefinition",
    "RepeatableMilestone",
    "Requirement",
    "RequirementItem",
    "RoomData",
    "SaveSquadConfig",
    "ScaleItemModifier",
    "SeasonDefinition",
    "SeasonDivisionDefinition",
    "SeasonDivisionReference",
    "SeasonDivisionSkillBoundary",
    "SeasonLeagueDefinition",
    "SeasonLeagueReference",
    "SeasonRewardTable",
    "SeasonRewardTableKey",
    "SeasonRewardTableRow",
    "SeasonStatus",
    "SegmentedContent",
    "SegmentedContentResponse",
    "ServerProperty",
    "Skill",
    "SkillDefinition",
    "SkillDefinitionReference",
    "SkillTierDefinition",
    "SkillUpgrade",
    "SocialStatus",
    "SocialStatusGuildBannerColor",
    "SocialStatusGuildBannerLogo",
    "SocialStatusIcon",
    "SocialStatusPortrait",
    "SocialStatusTitle",
    "Squad",
    "SquadCell",
    "StarterGuildDef",
    "Stat",
    "StatDef",
    "StatMod",
    "StatModDefinition",
    "StatModSetBonus",
    "StatModSetDefinition",
    "StatModStat",
    "StatProgression",
    "StatValueRange",
    "StatValueRangeNumber",
    "StorePromoDialog",
    "SummonStatTable",
    "SystemModifier",
    "Table",
    "TableRow",
    "TagTier",
    "TargetedStat",
    "TargetingSet",
    "TargetingWeight",
    "TerritoryBattleConflictZoneDefinition",
    "TerritoryBattleDefinition",
    "TerritoryBattlePlayerStatus",
    "TerritoryBattleResult",
    "TerritoryBattleStatus",
    "TerritoryBonusZoneDefinition",
    "TerritoryConflictZoneStatus",
    "TerritoryCovertZoneDefinition",
    "TerritoryCovertZoneStatus",
    "TerritoryGuildProfile",
    "TerritoryLocalNote",
    "TerritoryMapStat",
    "TerritoryMapStatCategory",
    "TerritoryPlayerDatacronStatus",
    "TerritoryPlayerStat",
    "TerritoryPlayerUnitStatus",
    "TerritoryPlayerZoneStatus",
    "TerritoryReconPlatoonDefinition",
    "TerritoryReconSquadDefinition",
    "TerritoryReconZoneDefinition",
    "TerritoryReconZonePlatoon",
    "TerritoryReconZoneSquad",
    "TerritoryReconZoneStatus",
    "TerritoryReconZoneUnit",
    "TerritoryReward",
    "TerritoryRewardBracket",
    "TerritoryStatCovertZoneResult",
    "TerritoryStrikeZoneDefinition",
    "TerritoryStrikeZoneStatus",
    "TerritoryTournamentConflictZoneDefinition",
    "TerritoryTournamentDailyRewardTable",
    "TerritoryTournamentDailyRewardTableRow",
    "TerritoryTournamentDefinition",
    "TerritoryTournamentDivisionDefinition",
    "TerritoryTournamentDuelZoneDefinition",
    "TerritoryTournamentLeagueDefinition",
    "TerritoryWarConflictZoneDefinition",
    "TerritoryWarConflictZoneStatus",
    "TerritoryWarDefinition",
    "TerritoryWarGuildStatus",
    "TerritoryWarParticipant",
    "TerritoryWarPlayerStatus",
    "TerritoryWarPointStructure",
    "TerritoryWarResult",
    "TerritoryWarSquad",
    "TerritoryWarStatus",
    "TerritoryZoneDefinition",
    "TerritoryZoneStatus",
    "TimeZoneChangeConfig",
    "TimeZoneDefinition",
    "Unit",
    "UnitBattleStat",
    "UnitDef",
    "UnitDefPreview",
    "UnitGuideDefinition",
    "UnitGuideLayout",
    "UnitGuideLayoutLine",
    "UnitGuideLayoutTier",
    "UnitModRecommendation",
    "UnitReplacement",
    "UnitTierDef",
    "UnitTierSummary",
    "UnitUpgrade",
    "UnlockAnnouncementDefinition",
    "WarBracketDef",
    "WarDef",
    "WarNodeDef",
    "XpTable",
    "XpTableRow",
]


class Ability(TypedDict):
    """``Ability`` in the Comlink schema."""

    abilityType: int  # enum AbilityType
    aiParams: AbilityAIParams | None
    allyTargetingRuleId: str
    alwaysDisplayInBattleUi: bool
    applyTypeTooltipKey: str
    blockedLocKey: str
    blockingEffectId: str
    buttonLocation: int  # enum AbilityButtonLocationType
    confirmationMessage: MessageDialog | None
    cooldown: int
    cooldownType: int  # enum AbilityCooldownType
    descKey: str
    descriptiveTag: list[EffectTag]
    detailLocation: int  # enum UnitDetailsAbilityLocation
    effectReference: list[EffectReference]
    grantedPriority: int
    hideCooldownDescription: bool
    highlightWhenReadyInBattleUi: bool
    icon: str
    id: str
    interactsWithTag: list[EffectTag]
    nameKey: str
    prefabName: str
    shortDescKey: str
    stackingLineOverride: str
    subIcon: str
    synergy: AbilitySynergy | None
    tier: list[AbilityTier]
    triggerCondition: list[BattleCondition]
    ultimateChargeRequired: list[int]
    useAsReinforcementDesc: bool
    visualTarget: EffectTarget | None


class AbilityAIParams(TypedDict):
    """``AbilityAIParams`` in the Comlink schema."""

    preferredAllyTargetingRuleId: str
    preferredAllyTargetingRuleIdList: list[str]
    preferredEnemyTargetingRuleId: str
    preferredEnemyTargetingRuleIdList: list[str]
    requireAllyTargets: bool
    requireEnemyPreferredTargets: bool


class AbilityDecisionNode(TypedDict):
    """``AbilityDecisionNode`` in the Comlink schema."""

    chance: str  # int64
    decisionResult: AbilityDecisionResult | None
    decisionTarget: int  # enum AbilityDecisionTarget
    decisionType: int  # enum AbilityDecisionType
    negate: bool
    param: list[str]
    paramModifier: int  # enum AbilityDecisionParamModifier
    targetExcludeSelf: bool


class AbilityDecisionResult(TypedDict):
    """``AbilityDecisionResult`` in the Comlink schema."""

    allyTargetId: list[str]
    chosenAbilityTag: str
    decisionResultTarget: int  # enum AbilityDecisionResultTarget


class AbilityDecisionTree(TypedDict):
    """``AbilityDecisionTree`` in the Comlink schema."""

    abilityDecisionNode: list[AbilityDecisionNode]
    abilityDecisionTreeId: str


class AbilityModifierData(TypedDict):
    """``AbilityModifierData`` in the Comlink schema."""

    battleSide: int  # enum EffectTargetBattleSide
    icon: str
    tierKey: str
    tint: str


class AbilityReference(TypedDict):
    """``AbilityReference`` in the Comlink schema."""

    abilityId: str
    inheritMappingId: str
    overrideAlwaysDisplayInBattleUi: bool
    overrideDescKey: str
    overrideIcon: str
    overrideNameKey: str
    powerAdditiveTag: str
    requiredRarity: int  # enum Rarity
    requiredRelicTier: int  # enum RelicTier
    requiredSkillTier: int
    requiredTier: int  # enum UnitTier
    unlockRecipeId: str


class AbilitySynergy(TypedDict):
    """``AbilitySynergy`` in the Comlink schema."""

    groupedCategoryId: list[str]
    separateCategoryId: list[str]


class AbilityTier(TypedDict):
    """``AbilityTier`` in the Comlink schema."""

    blockedLocKey: str
    blockingEffectId: str
    cooldownMaxOverride: int
    descKey: str
    effectReference: list[EffectReference]
    interactsWithTag: list[EffectTag]
    upgradeDescKey: str


class ActionLink(TypedDict):
    """``ActionLink`` in the Comlink schema."""

    link: str
    type: int  # enum ActionLinkType


class AdditionalItemModifier(TypedDict):
    """``AdditionalItemModifier`` in the Comlink schema."""

    addedItem: list[BucketItem]


class ArtifactDefinition(TypedDict):
    """``ArtifactDefinition`` in the Comlink schema."""

    descriptionKey: str
    grantedAbility: list[MissionGrantedAbility]
    id: str
    nameKey: str
    powerLevel: int
    targetedStat: list[TargetedStat]
    texture: str
    tierId: str


class ArtifactTierDefinition(TypedDict):
    """``ArtifactTierDefinition`` in the Comlink schema."""

    iconKey: str
    id: str
    nameKey: str
    rarity: int  # enum Rarity


class BannerIncrement(TypedDict):
    """``BannerIncrement`` in the Comlink schema."""

    incrementAmount: int
    incrementPercent: int


class BattleCondition(TypedDict):
    """``BattleCondition`` in the Comlink schema."""

    conditionType: int  # enum ConditionType
    conditionValue: str
    priority: int


class BattleDetails(TypedDict):
    """``BattleDetails`` in the Comlink schema."""

    audioKey: str
    autoBattleEnabled: bool
    battleDurationLimit: str  # int64
    battleEncounter: list[CampaignNodeEncounter]
    battleSpeedAdjustable: bool
    combatType: int  # enum CombatType
    entryCategoryAllowed: EntryCategoryAllowed | None
    grantedAbility: list[MissionGrantedAbility]
    id: str
    pveDatacronAllowed: bool
    retreatEnabled: bool


class BattleEnvironment(TypedDict):
    """``BattleEnvironment`` in the Comlink schema."""

    audioPackage: list[str]
    prefab: str


class BattleUnitAbilityState(TypedDict):
    """``BattleUnitAbilityState`` in the Comlink schema."""

    abilityId: str
    cooldown: int


class BattleUnitState(TypedDict):
    """``BattleUnitState`` in the Comlink schema."""

    abilityState: list[BattleUnitAbilityState]
    battleContextMaxShield: str  # int64
    currentHealth: str  # int64
    currentShield: str  # int64
    hasFled: bool
    healthPercent: str
    isCommander: bool
    isDeployed: bool
    isUnscathed: bool
    maxHealth: str  # int64
    maxShield: str  # int64
    overkillDamage: str  # int64
    overkillItem: bool
    progressItem: bool
    shieldPercent: str
    turnPercent: str
    unitId: str


class BucketItem(TypedDict):
    """``BucketItem`` in the Comlink schema."""

    id: str
    maxQuantity: int
    minQuantity: int
    previewPriority: int
    primaryReward: bool
    rarity: int  # enum Rarity
    statMod: StatMod | None
    type: int  # enum ItemType
    unitLevel: int
    unitTier: int  # enum UnitTier


class CachedRaidRewards(TypedDict):
    """``CachedRaidRewards`` in the Comlink schema."""

    immediateRegularRankRewardPreview: list[RankRewardPreview]
    rankRewardPreview: list[RankRewardPreview]


class CalendarCategoryDefinition(TypedDict):
    """``CalendarCategoryDefinition`` in the Comlink schema."""

    id: str
    sortOrder: int
    textKey: str
    unlimited: bool


class CalendarExpiry(TypedDict):
    """``CalendarExpiry`` in the Comlink schema."""

    duration: str  # int64
    endTime: str  # int64
    expiryRequirement: Requirement | None


class CalendarVisuals(TypedDict):
    """``CalendarVisuals`` in the Comlink schema."""

    background: str
    button: str


class Campaign(TypedDict):
    """``Campaign`` in the Comlink schema."""

    campaignMap: list[CampaignMap]
    campaignType: int  # enum CampaignType
    dailyBattleCapKey: str
    descriptionKey: str
    entryCategoryAllowed: EntryCategoryAllowed | None
    grindEnabled: bool
    id: str
    image: str
    nameKey: str
    progress: int  # enum CampaignElementProgress
    unlockRequirementLocalizationKey: str


class CampaignCinematic(TypedDict):
    """``CampaignCinematic`` in the Comlink schema."""

    environment: Environment | None
    subsequentViewingEnvironment: Environment | None
    trigger: CinematicTrigger | None


class CampaignElementIdentifier(TypedDict):
    """``CampaignElementIdentifier`` in the Comlink schema."""

    campaignId: str
    campaignMapId: str
    campaignMissionId: str
    campaignNodeDifficulty: int  # enum CampaignNodeDifficulty
    campaignNodeId: str


class CampaignMap(TypedDict):
    """``CampaignMap`` in the Comlink schema."""

    campaignNodeDifficultyGroup: list[CampaignNodeDifficultyGroup]
    dailyBattleCapKey: str
    entryCategoryAllowed: EntryCategoryAllowed | None
    entryOwnershipRequirement: list[BucketItem]
    gameModeKey: str
    grindEnabled: bool
    id: str
    isPlayerSquadSupplied: bool
    progress: int  # enum CampaignElementProgress
    unlockRequirementLocalizationKey: str


class CampaignMissionEnemyPreview(TypedDict):
    """``CampaignMissionEnemyPreview`` in the Comlink schema."""

    baseEnemyItem: BucketItem | None
    displayedEnemy: bool
    enemyForceAlignment: int  # enum ForceAlignment
    enemyLevel: int
    enemyRelicTier: int  # enum RelicTier
    enemyTier: int  # enum UnitTier
    eraLevel: int
    eraThumbnailName: str
    isGalacticLegend: bool
    isUltimateUnlocked: bool
    omicronCount: int
    prefabName: str
    threatLevel: int  # enum ThreatLevel
    thumbnailName: str
    unitClass: int  # enum UnitClass
    zetaCount: int


class CampaignNode(TypedDict):
    """``CampaignNode`` in the Comlink schema."""

    campaignNodeMission: list[CampaignNodeMission]
    combatType: int  # enum CombatType
    cooldownConditionalOverrideKey: str
    cooldownKey: str
    dailyBattleCapKey: str
    dominantClass: int  # enum UnitClass
    entryCategoryAllowed: EntryCategoryAllowed | None
    firstTimeFinishCost: list[BucketItem]
    forceAlignment: int  # enum ForceAlignment
    grindEnabled: bool
    homePrefab: str
    id: str
    isCannon: bool
    nameKey: str
    progress: int  # enum CampaignElementProgress
    unlockRequirementLocalizationKey: str


class CampaignNodeDifficultyGroup(TypedDict):
    """``CampaignNodeDifficultyGroup`` in the Comlink schema."""

    campaignNode: list[CampaignNode]
    campaignNodeDifficulty: int  # enum CampaignNodeDifficulty
    dailyBattleCapKey: str
    entryCategoryAllowed: EntryCategoryAllowed | None
    grindEnabled: bool
    progress: int  # enum CampaignElementProgress
    unlockRequirementLocalizationKey: str


class CampaignNodeEncounter(TypedDict):
    """``CampaignNodeEncounter`` in the Comlink schema."""

    allowChanceMechanics: bool
    audioKey: str
    audioVictoryKey: str
    detailDescKey: str
    displayableEnemyId: list[str]
    displayableGrantedAbility: list[str]
    encounterCinematics: list[CampaignCinematic]
    encounterDescKey: str
    encounterDurationLimit: str  # int64
    encounterIcon: str
    encounterIconPosition: int
    encounterId: str
    encounterMessage: list[ContextualMessageGroup]
    environment: list[Environment]
    environmentCollectionId: str
    firstTimeEncounterMessage: list[ContextualMessageGroup]
    maxDeployedSquadSize: int
    pointsToComplete: str  # int64
    raidProgressColor: int  # enum ColorType
    scoreToComplete: str  # int64


class CampaignNodeMission(TypedDict):
    """``CampaignNodeMission`` in the Comlink schema."""

    activateCost: list[BucketItem]
    audioKey: str
    autoBattleEnabled: bool
    battleDurationLimit: str  # int64
    battleSpeedAdjustable: bool
    battleSupportAllowed: bool
    campaignNodeEncounter: list[CampaignNodeEncounter]
    coliseumPointSource: list[str]
    combatType: int  # enum CombatType
    conditionalEntryCostOverride: ConditionalBucket | None
    conditionalRewardsPreview: list[ConditionalBucket]
    cooldownConditionalOverrideKey: str
    cooldownKey: str
    dailyBattleCapKey: str
    descKey: str
    detailDescKey: str
    detailImage: str
    dynamicDescription: list[DynamicDescription]
    enemyPreview: list[BucketItem]
    enemyUnitPreview: list[CampaignMissionEnemyPreview]
    entryCategoryAllowed: EntryCategoryAllowed | None
    entryCostRequirement: list[BucketItem]
    featured: bool
    firstCompleteRewardPreview: list[BucketItem]
    forcedPlayerSquad: ForcedPlayerSquad | None
    grantedAbilities: list[MissionGrantedAbility]
    grindEnabled: bool
    groupImage: str
    groupNameKey: str
    hasForcedAlly: bool
    holonodePlanetPrefabName: str
    id: str
    immediateRegularRankRewardPreview: list[RankRewardPreview]
    instanceFirstCompleteRewardPreview: list[BucketItem]
    maxPointsPerAttempt: int
    nameKey: str
    nodeDisplayItem: int  # enum ItemType
    overviewLocKey: str
    playerAbilityRef: list[AbilityReference]
    position: Position | None
    prefab: str
    progress: int  # enum CampaignElementProgress
    pveDatacronAllowed: bool
    raidConfigId: str
    raidPointsStructure: RaidPointsStructure | None
    rankRewardPreview: list[RankRewardPreview]
    recommendationKey: str
    recommendedEraLevel: int
    recommendedGp: int
    recommendedUnitGp: int
    requirementOverrideKey: str
    retreatEnabled: bool
    rewardPreview: list[BucketItem]
    shortNameKey: str
    simmableOverrideEnabled: bool
    unitReplacement: list[UnitReplacement]
    unlockRequirementId: str
    unlockRequirementLocalizationKey: str
    visibilityRequirementId: str
    volatileAccess: bool


class CantinaCharacterDialog(TypedDict):
    """``CantinaCharacterDialog`` in the Comlink schema."""

    texture: str


class Category(TypedDict):
    """``Category`` in the Comlink schema."""

    descKey: str
    id: str
    uiFilter: list[int]  # enum CombatType
    visible: bool


class Challenge(TypedDict):
    """``Challenge`` in the Comlink schema."""

    actionLinkDef: ActionLink | None
    claimDisabled: bool
    claimDisabledMessageKey: str
    claimRequirement: Requirement | None
    claimType: int  # enum ChallengeClaimType
    descKey: str
    descParameterKey: list[str]
    detailsKey: str
    hiddenInMainQuests: bool
    id: str
    messageGroup: ContextualMessageGroup | None
    nameKey: str
    nextChallengeId: str
    platformAchievementId: str
    priority: int
    reward: list[BucketItem]
    rewardDescKey: str
    rewardDialogKey: str
    rewardPoints: int
    rewardPopupEnabled: bool
    rewardRatio: float
    rewardRedirectToHome: bool
    rewardType: int  # enum ChallengeRewardType
    starterGuildGraduation: bool
    styleId: str
    task: list[ChallengeTask]
    type: int  # enum ChallengeType
    viewRequirement: Requirement | None


class ChallengeStyle(TypedDict):
    """``ChallengeStyle`` in the Comlink schema."""

    audioKey: str
    buttonIcon: str
    characterIcon: str
    characterNameKey: str
    characterRewardIcon: str
    completeKey: str
    id: str
    questTitleKey: str


class ChallengeTask(TypedDict):
    """``ChallengeTask`` in the Comlink schema."""

    actionLinkDef: ActionLink | None
    descKey: str
    hideToast: bool
    id: str
    nameKey: str


class CharacterDialog(TypedDict):
    """``CharacterDialog`` in the Comlink schema."""

    animations: list[str]
    audioKey: str
    characterPrefab: str
    layout: str
    useHologramEffect: bool


class CharacterQuestLine(TypedDict):
    """``CharacterQuestLine`` in the Comlink schema."""

    characterQuestBlock: list[QuestBlockDefinition]
    endTime: str  # int64
    image: str
    startTime: str  # int64
    titleKey: str
    unitId: str


class CinematicTrigger(TypedDict):
    """``CinematicTrigger`` in the Comlink schema."""

    triggerCondition: str


class ClientCacheEntry(TypedDict):
    """``ClientCacheEntry`` in the Comlink schema."""

    domain: int  # enum ClientCacheDomain
    version: int


class ClientQualityData(TypedDict):
    """``ClientQualityData`` in the Comlink schema."""

    flag: list[str]
    gcActivityLevel: int  # enum GcActivityLevel
    memoryLevel: int  # enum MemoryLevel
    performanceLevel: int  # enum PerformanceLevel
    vfxAllocationLevel: int  # enum VfxAllocationLevel


class ColiseumBossDefinition(TypedDict):
    """``ColiseumBossDefinition`` in the Comlink schema."""

    bossHighlightText: str
    bossRewardTable: list[ColiseumBossRewardTableDefinition]
    cantinaPrefab: str
    environmentPrefab: str
    identifier: CampaignElementIdentifier | None
    longIntroCinematic: str
    mediumIntroCinematic: str
    shortIntroCinematic: str
    squadType: int  # enum SquadType
    unitPrefab: str


class ColiseumBossRewardTableDefinition(TypedDict):
    """``ColiseumBossRewardTableDefinition`` in the Comlink schema."""

    bossProgressionRewardPreview: list[RankRewardPreview]
    bossProgressionRewardTableId: str
    missionId: str


class ColiseumBossSchedule(TypedDict):
    """``ColiseumBossSchedule`` in the Comlink schema."""

    bossIndex: int
    endTime: str  # int64
    eraDayIndex: int
    reviewTime: str  # int64
    startTime: str  # int64


class ColiseumDefinition(TypedDict):
    """``ColiseumDefinition`` in the Comlink schema."""

    bossDefinition: list[ColiseumBossDefinition]
    bossSchedule: list[ColiseumBossSchedule]
    dailyRankRewardPreview: list[RankRewardPreview]
    dailyRankRewardTableId: str


class ConditionalBucket(TypedDict):
    """``ConditionalBucket`` in the Comlink schema."""

    bucketItem: list[BucketItem]
    requirementId: str


class ConfigEntry(TypedDict):
    """``ConfigEntry`` in the Comlink schema."""

    key: str
    value: str


class ConquestDefinition(TypedDict):
    """``ConquestDefinition`` in the Comlink schema."""

    chaseCharacterTexture: str
    conquestDifficulty: list[ConquestDifficulty]
    conquestPassPopupBackground: str
    conquestPassPopupCharacter: str
    consumableDetail: list[ConsumableDetails]
    descriptionKey: str
    id: str
    miscEntry: list[ConquestPurchasePassMiscTextEntry]
    nameKey: str
    staminaStatAllowlist: str
    visibility: list[ConquestVisibility]


class ConquestDifficulty(TypedDict):
    """``ConquestDifficulty`` in the Comlink schema."""

    id: int  # enum CampaignNodeDifficulty
    immediateRankRewardPreview: list[RankRewardPreview]
    minGp: int
    nameKey: str
    premiumImmediateRankRewardPreview: list[RankRewardPreview]
    rankRewardPreview: list[RankRewardPreview]
    recommendedMinGp: int
    sector: list[ConquestSector]


class ConquestMission(TypedDict):
    """``ConquestMission`` in the Comlink schema."""

    battleDetails: BattleDetails | None
    conditionalRewardsPreview: list[ConditionalBucket]
    entryCostRequirement: list[BucketItem]
    id: str
    instanceFirstCompleteRewardPreview: list[BucketItem]
    recommendationKey: str
    rewardPreview: list[BucketItem]


class ConquestNode(TypedDict):
    """``ConquestNode`` in the Comlink schema."""

    conquestCompletionNode: bool
    conquestMissionId: str
    enemyUnitPreview: list[CampaignMissionEnemyPreview]
    finishSector: bool
    id: str
    nameKey: str
    style: int  # enum ConquestNodeStyle
    type: int  # enum ConquestNodeType
    unlockRequirementId: str


class ConquestPurchasePassMiscTextEntry(TypedDict):
    """``ConquestPurchasePassMiscTextEntry`` in the Comlink schema."""

    spriteName: str
    textId: str
    type: int  # enum ConquestPurchasePassMiscTextEntryType


class ConquestSector(TypedDict):
    """``ConquestSector`` in the Comlink schema."""

    artTile: str
    backgroundPrefabName: str
    environmentTitleKey: str
    id: str
    node: list[ConquestNode]
    prefabName: str
    titleKey: str


class ConquestVisibility(TypedDict):
    """``ConquestVisibility`` in the Comlink schema."""

    distance: int
    type: int  # enum ConquestNodeType


class ConsumableDefinition(TypedDict):
    """``ConsumableDefinition`` in the Comlink schema."""

    activeTimeInSeconds: str  # int64
    consumableTypeId: str
    descriptionKey: str
    effectIconKey: str
    energyRegenTimeReduction: int
    grantedAbility: list[MissionGrantedAbility]
    iconKey: str
    id: str
    nameKey: str
    staminaRecovery: int
    staminaRegenTimeReduction: int
    targetedStat: list[TargetedStat]
    tierId: str
    totalBattleUse: int


class ConsumableDetails(TypedDict):
    """``ConsumableDetails`` in the Comlink schema."""

    maxCount: int
    typeId: str


class ConsumableTierDefinition(TypedDict):
    """``ConsumableTierDefinition`` in the Comlink schema."""

    effectIconFrameKey: str
    iconKey: str
    id: str
    nameKey: str
    rarity: int  # enum Rarity


class ConsumableType(TypedDict):
    """``ConsumableType`` in the Comlink schema."""

    descriptionKey: str
    iconKey: str
    nameKey: str
    typeId: str


class ContentSegment(TypedDict):
    """``ContentSegment`` in the Comlink schema."""

    files: list[ContentSegmentFile]
    name: str


class ContentSegmentFile(TypedDict):
    """``ContentSegmentFile`` in the Comlink schema."""

    filters: str
    groupId: str
    id: str
    path: str
    size: int


class ContextualMessage(TypedDict):
    """``ContextualMessage`` in the Comlink schema."""

    actionLink: str
    actionLinkDef: ActionLink | None
    appearEvent: list[str]
    canDismissWhileHidden: bool
    cantinaCharacterDialog: CantinaCharacterDialog | None
    characterDialog: CharacterDialog | None
    clientRequirement: Requirement | None
    dismissEvent: list[str]
    ftueSubStep: int
    hideEvent: list[str]
    id: str
    messageContextData: MessageContextData | None
    nextMessageId: str
    nextMessageIdDecline: str
    pointAt: PointAtElement | None
    showExitButton: bool
    storePromoDialog: StorePromoDialog | None
    textKey: str
    titleKey: str
    type: int  # enum ContextualMessageType


class ContextualMessageGroup(TypedDict):
    """``ContextualMessageGroup`` in the Comlink schema."""

    canDismissWhileHidden: bool
    endTime: str  # int64
    groupId: str
    isFtue: bool
    message: list[ContextualMessage]
    priority: int
    startMessage: str
    startTime: str  # int64


class ContextualStoreItem(TypedDict):
    """``ContextualStoreItem`` in the Comlink schema."""

    id: str
    storeItemId: list[str]


class ConversionItem(TypedDict):
    """``ConversionItem`` in the Comlink schema."""

    id: str
    pointValue: int
    type: int  # enum ItemType


class ConversionItemPrioritized(TypedDict):
    """``ConversionItemPrioritized`` in the Comlink schema."""

    item: ConversionItem | None
    priority: int


class ConversionSet(TypedDict):
    """``ConversionSet`` in the Comlink schema."""

    consumable: list[ConversionItem]
    output: ConversionItemPrioritized | None
    surplus: ConversionItem | None


class Cooldown(TypedDict):
    """``Cooldown`` in the Comlink schema."""

    id: str
    refreshCost: BucketItem | None


class CraftingMaterialDef(TypedDict):
    """``CraftingMaterialDef`` in the Comlink schema."""

    actionLinkLookup: list[LookupActionLink]
    descKey: str
    iconKey: str
    id: str
    lookupMission: list[LookupMission]
    nameKey: str
    obtainableTime: str  # int64
    raidImmediateLookup: list[LookupMission]
    raidLookup: list[LookupMission]
    rarity: int  # enum Rarity
    recipeId: str
    sellValue: CurrencyItem | None
    tier: int  # enum UnitTier
    trainingCost: int
    trainingCostMaxLevel: int
    type: int  # enum MaterialType
    unitDefReference: str
    xpValue: int


class CrewMember(TypedDict):
    """``CrewMember`` in the Comlink schema."""

    skillReference: list[SkillDefinitionReference]
    skilllessCrewAbilityId: str
    slot: int
    unitId: str


class CurrencyItem(TypedDict):
    """``CurrencyItem`` in the Comlink schema."""

    bonusQuantity: int
    currency: int  # enum CurrencyType
    quantity: str  # int64


class DailyActionCap(TypedDict):
    """``DailyActionCap`` in the Comlink schema."""

    id: str
    maxActions: int
    purchaseCost: list[BucketItem]
    unlimitedPurchases: bool


class DailyLoginRewardDefinition(TypedDict):
    """``DailyLoginRewardDefinition`` in the Comlink schema."""

    catchUp: int  # enum CalendarCatchUp
    catchupCost: BucketItem | None
    category: str
    completionBehavior: int  # enum CalendarCompletionBehavior
    defaultBucketItem: BucketItem | None
    delayFirstReward: bool
    expiry: CalendarExpiry | None
    icon: str
    id: str
    message: str
    missedConsequence: int  # enum CalendarMissedConsequence
    monthly: bool
    resetTimeOffset: str  # int64
    reward: list[BucketItem]
    title: str
    useServerResetTime: bool
    visualOverride: CalendarVisuals | None


class Datacron(TypedDict):
    """``Datacron`` in the Comlink schema."""

    affix: list[DatacronAffix]
    focused: bool
    id: str
    locked: bool
    rerollCount: int
    rerollIndex: int
    rerollOption: list[DatacronAffix]
    setId: int
    tag: list[str]
    templateId: str


class DatacronAffix(TypedDict):
    """``DatacronAffix`` in the Comlink schema."""

    abilityId: str
    requiredRelicTier: int  # enum RelicTier
    requiredUnitTier: int  # enum UnitTier
    scopeIcon: str
    statType: int  # enum UnitStat
    statValue: str  # int64
    tag: list[str]
    targetRule: str


class DatacronAffixTemplate(TypedDict):
    """``DatacronAffixTemplate`` in the Comlink schema."""

    abilityId: str
    maxTier: int
    minTier: int
    scopeIcon: str
    statType: int  # enum UnitStat
    statValueMax: str  # int64
    statValueMin: str  # int64
    tag: list[str]
    targetRule: str


class DatacronAffixTemplateSet(TypedDict):
    """``DatacronAffixTemplateSet`` in the Comlink schema."""

    affix: list[DatacronAffixTemplate]
    id: str


class DatacronBattleStat(TypedDict):
    """``DatacronBattleStat`` in the Comlink schema."""

    affix: list[DatacronAffix]
    highestTierApplied: int
    id: str
    setId: int
    tag: list[str]
    templateId: str


class DatacronHelpEntry(TypedDict):
    """``DatacronHelpEntry`` in the Comlink schema."""

    body: str
    title: str


class DatacronSet(TypedDict):
    """``DatacronSet`` in the Comlink schema."""

    detailPrefab: str
    displayName: str
    expirationTimeMs: str  # int64
    focusedTier: list[DatacronSetTier]
    icon: str
    id: int
    setMaterial: list[DatacronSetMaterial]
    tier: list[DatacronSetTier]


class DatacronSetMaterial(TypedDict):
    """``DatacronSetMaterial`` in the Comlink schema."""

    dustGrantRecipeId: str
    materialId: str
    quantityPerDustGrant: int


class DatacronSetTier(TypedDict):
    """``DatacronSetTier`` in the Comlink schema."""

    dustGrantRecipeId: str
    id: int
    rerollCostRecipeId: list[str]
    scopeIdentifier: int  # enum DatacronScopeIdentifier
    upgradeCostRecipeId: str


class DatacronTemplate(TypedDict):
    """``DatacronTemplate`` in the Comlink schema."""

    allowReroll: bool
    fixedTag: list[str]
    focused: bool
    focusedIcon: str
    focusedPrefab: str
    id: str
    initialTiers: int
    maxRerolls: int
    referenceTemplateId: str
    setId: int
    tier: list[DatacronTemplateTier]


class DatacronTemplateTier(TypedDict):
    """``DatacronTemplateTier`` in the Comlink schema."""

    affixTemplateSetId: list[str]
    id: int
    initialAffixTemplateSetIds: list[str]
    overrideScopeIdentifier: int  # enum DatacronScopeIdentifier
    overrideUpgradeCostRecipeId: str
    requiredRelicTier: int  # enum RelicTier
    requiredUnitTier: int  # enum UnitTier


class DynamicDescription(TypedDict):
    """``DynamicDescription`` in the Comlink schema."""

    abilityDescriptionKey: str
    abilityNameKey: str
    abilityTexture: str
    backgroundOverrideSprite: str
    descriptionType: int  # enum DynamicDescriptionType
    headerKey: str
    marginLeft: int
    textAlignment: int  # enum DynamicDescriptionTextAlignmentType
    textColumn: list[DynamicDescriptionTextColumn]
    textKey: str
    unitNameKey: str
    unitTexture: str


class DynamicDescriptionTextColumn(TypedDict):
    """``DynamicDescriptionTextColumn`` in the Comlink schema."""

    bodyAlignment: int  # enum DynamicDescriptionTextAlignmentType
    bodyKey: str
    headerKey: str
    tag: str


class EADPParameters(TypedDict):
    """``EADPParameters`` in the Comlink schema."""

    eaMobileClientId: str
    eadpAchievementCode: str
    eadpAllowedCryptKey: str
    eadpBaseUrl: str
    eadpBaseUrlClient: str
    eadpClientId: str
    eadpClientSecret: str
    eadpCommerceGroupName: str
    eadpContentId: str
    eadpEncryptSeed: str
    eadpEnsApiKey: str
    eadpEnsApiSecret: str
    eadpEnsGameId: str
    eadpEnv: str
    eadpMultiplayerId: str
    eadpProductId: str
    eadpSellId: str
    eadpTitle: str
    eadpTitleId: str
    eadpUmClientId: str
    eadpWindowsAchievementCode: str
    eadpWindowsCommerceGroupName: str
    eadpWindowsContentId: str
    eadpWindowsEncryptSeed: str
    eadpWindowsMultiplayerId: str
    eadpWindowsTitle: str


class Effect(TypedDict):
    """``Effect`` in the Comlink schema."""

    additiveAmountDecimal: str  # int64
    applyEffectEnabled: bool
    applyEffectLabel: str
    applyType: int  # enum EffectApplyType
    blackboardCompareName: str
    blackboardName: str
    chance: int
    contextIndex: list[int]
    contextMultiplierDecimal: int
    damageType: int  # enum EffectDamageType
    descriptiveTag: list[EffectTag]
    effectDefinition: list[Effect]
    effectReference: list[EffectReference]
    effectedTag: list[EffectTag]
    expirationCondition: list[BattleCondition]
    expireOnApplication: bool
    iconColor: str
    id: str
    ignoreDamageAnimation: bool
    infiniteCycleEffect: list[str]
    maxBonusMoves: int
    multiplierAmountDecimal: int
    param: list[str]
    persistentIcon: str
    persistentIconGroupable: bool
    persistentIconOverlay: str
    persistentIconPriority: int
    persistentLocKey: str
    persistentVfxReference: PersistentVfxReference | None
    replaceTableId: str
    resultVarianceDecimal: int
    stackingLineOverride: str
    summonCount: int
    summonEffect: list[Effect]
    summonEnableInitialVfx: bool
    summonEraLevel: int
    summonId: str
    summonLevel: int
    summonMarkerIndex: int
    summonRarity: int  # enum Rarity
    summonSquadIncrease: int
    summonTier: int  # enum UnitTier
    target: list[EffectTarget]
    triggerCondition: list[BattleCondition]
    triggerOnApplication: bool
    triggeredLocKey: str
    triggeredVfx: str
    type: int  # enum EffectType


class EffectReference(TypedDict):
    """``EffectReference`` in the Comlink schema."""

    contextIndex: list[int]
    id: str
    maxBonusMove: int


class EffectTag(TypedDict):
    """``EffectTag`` in the Comlink schema."""

    exclude: bool
    tag: str


class EffectTagCriteria(TypedDict):
    """``EffectTagCriteria`` in the Comlink schema."""

    exclude: bool
    tag: str


class EffectTarget(TypedDict):
    """``EffectTarget`` in the Comlink schema."""

    activeEffectTagCriteria: list[EffectTagCriteria]
    battleDeploymentState: int  # enum BattleDeploymentState
    battleSide: int  # enum EffectTargetBattleSide
    category: EffectTargetCategoryCriteria | None
    excludeSelectedTarget: bool
    excludeSelf: bool
    forceAlignment: list[int]  # enum ForceAlignment
    healthState: int  # enum UnitHealthState
    id: str
    requiredActiveEffectTagCriteria: list[EffectTagCriteria]
    requiredCategory: EffectTargetCategoryCriteria | None
    statValue: list[StatValueRange]
    unitClass: list[int]  # enum UnitClass
    unitSelect: int  # enum EffectTargetUnitSelect


class EffectTargetCategory(TypedDict):
    """``EffectTargetCategory`` in the Comlink schema."""

    categoryId: str
    exclude: bool


class EffectTargetCategoryCriteria(TypedDict):
    """``EffectTargetCategoryCriteria`` in the Comlink schema."""

    category: list[EffectTargetCategory]
    categoryId: list[str]
    exclude: bool


class EnergyRewardDefinition(TypedDict):
    """``EnergyRewardDefinition`` in the Comlink schema."""

    claimableDescKey: str
    claimableTitleKey: str
    energyType: int  # enum EnergyType
    instance: list[EnergyRewardInstance]
    showRequirement: Requirement | None
    upcomingDescKey: str
    upcomingTitleKey: str


class EnergyRewardInstance(TypedDict):
    """``EnergyRewardInstance`` in the Comlink schema."""

    amount: int
    duration: int
    start: int
    type: int  # enum EnergyRewardInstanceType


class EntryCategoryAllowed(TypedDict):
    """``EntryCategoryAllowed`` in the Comlink schema."""

    bigUnitLimit: int
    categoryId: list[str]
    commanderCategoryId: list[str]
    eraExclusive: bool
    excludeCategoryId: list[str]
    legendLimit: int
    mandatoryDatacron: MandatoryDatacron | None
    mandatoryRosterUnit: list[MandatoryRosterUnit]
    matchType: int  # enum CategoryMatchType
    maximumAllowedUnitQuantity: int
    maximumReinforcement: int
    minimumAbilityLevelAll: int
    minimumAbilityLevelAvg: int
    minimumEraLevel: int
    minimumGalacticPower: int
    minimumModRarity: int  # enum Rarity
    minimumOwnedUnitQuantity: int
    minimumReinforcement: int
    minimumRelicTier: int  # enum RelicTier
    minimumRequiredUnitQuantity: int
    minimumUnitLevel: int
    minimumUnitRarity: int  # enum Rarity
    minimumUnitTier: int  # enum UnitTier
    unitGuideMinimumRequiredUnitQuantity: int


class Environment(TypedDict):
    """``Environment`` in the Comlink schema."""

    layout: str
    layoutPrefab: str
    prefab: str


class EnvironmentCollection(TypedDict):
    """``EnvironmentCollection`` in the Comlink schema."""

    battleEnvironment: list[Environment]
    id: str


class EpisodeDefinition(TypedDict):
    """``EpisodeDefinition`` in the Comlink schema."""

    characterQuestLine: list[CharacterQuestLine]
    endTime: str  # int64
    episodePassIcon: str
    episodePassIconFree: str
    episodePassIconPremium: str
    episodeQuestBlock: list[QuestBlockDefinition]
    id: str
    introQuestBlock: list[QuestBlockDefinition]
    objectivesViewBackground: str
    premiumImmediateRankRewardPreview: list[RankRewardPreview]
    purchasePassPopupBackground: str
    purchasePassPopupCenterImageBack: str
    purchasePassPopupCenterImageFront: str
    regularImmediateRankRewardPreview: list[RankRewardPreview]
    repeatableMilestone: RepeatableMilestone | None
    startTime: str  # int64
    title: str


class EquipmentDef(TypedDict):
    """``EquipmentDef`` in the Comlink schema."""

    actionLinkLookup: list[LookupActionLink]
    equipmentStat: StatDef | None
    findFlowDisabled: bool
    iconKey: str
    id: str
    lookupMission: list[LookupMission]
    mark: str
    nameKey: str
    obtainableTime: str  # int64
    raidImmediateLookup: list[LookupMission]
    raidLookup: list[LookupMission]
    recipeId: str
    requiredLevel: int
    requiredRarity: int  # enum Rarity
    sellValue: CurrencyItem | None
    tier: int  # enum UnitTier
    type: int  # enum EquipmentType


class EquipmentSlot(TypedDict):
    """``EquipmentSlot`` in the Comlink schema."""

    equipmentId: str
    slot: int


class EraArenaDefinition(TypedDict):
    """``EraArenaDefinition`` in the Comlink schema."""

    dailyRankRewardPreview: list[RankRewardPreview]
    eraArenaHomeEnvironment: str
    eraArenaPanelTexture: str
    eraBattleEnvironmentCollectionId: str
    pointStructure: EraArenaPointStructure | None
    weeklyRankRewardPreview: list[RankRewardPreview]


class EraArenaPlayerProfile(TypedDict):
    """``EraArenaPlayerProfile`` in the Comlink schema."""

    previousDayRank: int
    previousDaySquad: Squad | None


class EraArenaPointStructure(TypedDict):
    """``EraArenaPointStructure`` in the Comlink schema."""

    attempt: int
    opponentMissingHealth: BannerIncrement | None
    opponentMissingProtection: BannerIncrement | None
    playerRemainingHealth: BannerIncrement | None
    playerRemainingProtection: BannerIncrement | None
    playerUninjuredUnit: int
    victory: int
    winHard: int
    winNormal: int


class EraDefinition(TypedDict):
    """``EraDefinition`` in the Comlink schema."""

    coliseum: ColiseumDefinition | None
    endTimeMs: str  # int64
    episode: list[str]
    eraArena: EraArenaDefinition | None
    eraFrameTable: str
    eraLevel: list[EraLevelDefinition]
    eraShardCount: int
    eraStartJourneyUnitTexture: str
    eraStartMarqueeTexture: str
    eraStartMarqueeTextureBackground: str
    eraSummaryTexture: str
    eraSummaryTextureBackground: str
    eraUnitId: list[str]
    expectedEraUnitCount: int
    icon: str
    id: str
    journeyUnit: str
    largeIcon: str
    loanedUnit: list[LoanedUnitEraDefinition]
    maxLoanedUnitEraLevel: int
    missingJourneyUnit: bool
    nameKey: str
    overchargeConfig: OverchargeConfig | None
    sharedCategory: list[str]
    startTimeMs: str  # int64
    startingLoanedUnitEraLevel: int
    totalEraLevelsRewardPreview: list[RankRewardPreview]


class EraLevelDefinition(TypedDict):
    """``EraLevelDefinition`` in the Comlink schema."""

    currentAbilityLevel: int
    currentGearPieces: int
    currentGearTier: int  # enum UnitTier
    currentRelicTier: int  # enum RelicTier
    currentUnitLevel: int
    level: int
    majorMilestone: bool
    requiredRarity: int  # enum Rarity
    upgradeRecipeId: str


class EraUnitStatGroupStatus(TypedDict):
    """``EraUnitStatGroupStatus`` in the Comlink schema."""

    id: str
    level: int


class EraUnitStatus(TypedDict):
    """``EraUnitStatus`` in the Comlink schema."""

    appliedOverchargePoints: int
    eraLevel: int
    statGroupStatus: list[EraUnitStatGroupStatus]
    unitBaseId: str


class EventBonus(TypedDict):
    """``EventBonus`` in the Comlink schema."""

    descKey: str
    iconKey: str
    id: str
    nameKey: str
    scoreModifier: float


class EventSampling(TypedDict):
    """``EventSampling`` in the Comlink schema."""

    eventId: str
    nonSpenderValue: int
    spenderValue: int


class Events(TypedDict):
    """The ``/getEvents`` response."""

    gameEvent: list[GameEvent]


class Feat(TypedDict):
    """``Feat`` in the Comlink schema."""

    challengeId: str


class ForcedPlayerSquad(TypedDict):
    """``ForcedPlayerSquad`` in the Comlink schema."""

    squad: Squad | None
    squadUnit: list[Unit]


class GalacticBundle(TypedDict):
    """``GalacticBundle`` in the Comlink schema."""

    id: str
    info: str
    inventoryItem: list[BucketItem]
    primaryGalacticBundle: bool
    tabs: list[GalacticBundleTab]
    targetPlayerLevel: int
    unitUpgrade: list[UnitUpgrade]


class GalacticBundleMainElement(TypedDict):
    """``GalacticBundleMainElement`` in the Comlink schema."""

    description: str
    elementType: int  # enum GalacticBundleMainElementType
    image: str
    inventoryType: int  # enum GalacticBundleMainElementInventoryType
    page: list[GalacticBundleMainElementPage]
    title: str


class GalacticBundleMainElementPage(TypedDict):
    """``GalacticBundleMainElementPage`` in the Comlink schema."""

    description: list[str]
    image: str
    sprite: list[str]
    title: str


class GalacticBundleTab(TypedDict):
    """``GalacticBundleTab`` in the Comlink schema."""

    image: str
    mainElement: GalacticBundleMainElement | None
    text: str


class GameData(TypedDict):
    """The ``/data`` response."""

    ability: list[Ability]
    abilityDecisionTree: list[AbilityDecisionTree]
    artifactDefinition: list[ArtifactDefinition]
    artifactTierDefinition: list[ArtifactTierDefinition]
    battleEnvironments: list[BattleEnvironment]
    battleTargetingRule: list[EffectTarget]
    calendarCategoryDefinition: list[CalendarCategoryDefinition]
    campaign: list[Campaign]
    category: list[Category]
    challenge: list[Challenge]
    challengeStyle: list[ChallengeStyle]
    conquestDefinition: list[ConquestDefinition]
    conquestMission: list[ConquestMission]
    consumableDefinition: list[ConsumableDefinition]
    consumableTierDefinition: list[ConsumableTierDefinition]
    consumableType: list[ConsumableType]
    cooldown: list[Cooldown]
    dailyActionCap: list[DailyActionCap]
    dailyLoginRewardDefinition: list[DailyLoginRewardDefinition]
    datacronAffixTemplateSet: list[DatacronAffixTemplateSet]
    datacronHelpEntry: list[DatacronHelpEntry]
    datacronSet: list[DatacronSet]
    datacronTemplate: list[DatacronTemplate]
    displayableEnemy: list[UnitDefPreview]
    effect: list[Effect]
    effectIconPriority: list[str]
    energyReward: list[EnergyRewardDefinition]
    environmentCollection: list[EnvironmentCollection]
    episodeDefinition: list[EpisodeDefinition]
    equipment: list[EquipmentDef]
    eraDefinition: list[EraDefinition]
    eventBonus: list[EventBonus]
    eventSampling: list[EventSampling]
    galacticBundle: list[GalacticBundle]
    guildBanner: GuildBannerDef | None
    guildExchangeItem: list[GuildExchangeItem]
    guildRaid: list[GuildRaid]
    guildRaidGlobalConfig: GuildRaidGlobalConfig | None
    helpEntry: list[HelpEntry]
    lightspeedToken: list[LightspeedTokenDefinition]
    linkedStoreItem: list[LinkedStoreItem]
    linkingReward: BucketItem | None
    material: list[CraftingMaterialDef]
    modRecommendation: list[ModRecommendation]
    mysteryBox: list[MysteryBoxDefinition]
    mysteryStatMod: list[MysteryStatModDefinition]
    overchargeDefinition: list[OverchargeDefinition]
    overchargePointMissionLookup: OverchargePointMissionLookupItem | None
    overchargeStatGroup: list[OverchargeStatGroup]
    persistentVfx: list[PersistentVfx]
    playerPortrait: list[PlayerPortraitDefinition]
    playerTitle: list[PlayerTitleDefinition]
    powerUpBundle: list[PowerUpBundle]
    raidConfig: list[GuildRaidConfig]
    recipe: list[Recipe]
    recommendedSquad: list[RecommendedSquad]
    relicTierDefinition: list[RelicTierDefinition]
    requirement: list[Requirement]
    savedSquadConfig: list[SaveSquadConfig]
    scavengerConversionSet: list[ConversionSet]
    seasonDefinition: list[SeasonDefinition]
    seasonDivisionDefinition: list[SeasonDivisionDefinition]
    seasonLeagueDefinition: list[SeasonLeagueDefinition]
    seasonRewardTable: list[SeasonRewardTable]
    skill: list[SkillDefinition]
    socialStatus: SocialStatus | None
    starterGuild: list[StarterGuildDef]
    statMod: list[StatModDefinition]
    statModSet: list[StatModSetDefinition]
    statProgression: list[StatProgression]
    table: list[Table]
    targetingSet: list[TargetingSet]
    territoryBattleDefinition: list[TerritoryBattleDefinition]
    territoryTournamentDailyRewardTable: TerritoryTournamentDailyRewardTable | None
    territoryTournamentDefinition: list[TerritoryTournamentDefinition]
    territoryTournamentDivisionDefinition: list[TerritoryTournamentDivisionDefinition]
    territoryTournamentLeagueDefinition: list[TerritoryTournamentLeagueDefinition]
    territoryWarDefinition: list[TerritoryWarDefinition]
    timeZoneChangeConfig: TimeZoneChangeConfig | None
    unitGuideDefinition: list[UnitGuideDefinition]
    unitGuideLayout: list[UnitGuideLayout]
    units: list[UnitDef]
    unlockAnnouncementDefinition: list[UnlockAnnouncementDefinition]
    warDefinition: list[WarDef]
    xpTable: list[XpTable]


class GameEvent(TypedDict):
    """``GameEvent`` in the Comlink schema."""

    campaignElementIdentifier: CampaignElementIdentifier | None
    combatType: int  # enum CombatType
    conquestId: str
    defensiveSquadType: int  # enum SquadType
    defensiveSquadUsageCostEnabled: bool
    descKey: str
    descKeyUnitCriteriaMet: str
    detailsType: int  # enum GameEventDetailsType
    encounterMessage: list[ContextualMessageGroup]
    environment: list[Environment]
    factionImage: str
    feat: list[Feat]
    hideCompleted: bool
    icon: str
    iconAttack: str
    iconJoin: str
    iconSetDefense: str
    id: str
    image: str
    imageEffect: str
    instance: list[GameEventInstance]
    linkedStoreItemId: list[str]
    marqueeUnitBaseId: str
    marqueeUnitTexture: str
    nameKey: str
    previewKey: str
    priority: int
    pushNotificationDescKey: str
    pushNotificationTitleKey: str
    rankRewardPreview: list[RankRewardPreview]
    reviewKey: str
    seasonDefId: str
    showFutureEventsInFindFlow: bool
    squadType: int  # enum SquadType
    status: int  # enum GameEventStatus
    summaryKey: str
    territoryMapId: str
    type: int  # enum GameEventType
    uiLocation: int  # enum GameEventUILocation
    unlockRequirementId: str
    unlockRequirementLocalizationKey: str


class GameEventInstance(TypedDict):
    """``GameEventInstance`` in the Comlink schema."""

    campaignElementIdentifier: CampaignElementIdentifier | None
    defensiveSquadSaveTimeLimit: str  # int64
    defensiveSquadSize: int
    displayEndTime: str  # int64
    displayStartTime: str  # int64
    endTime: str  # int64
    entryCategoryAllowed: EntryCategoryAllowed | None
    id: str
    joined: bool
    linkedEventId: list[str]
    rankRewardPreview: list[RankRewardPreview]
    rewardPreview: list[BucketItem]
    rewardTime: str  # int64
    rosterRefreshTime: str  # int64
    startTime: str  # int64
    summaryKey: str
    supportsPushNotifications: bool
    systemModifier: SystemModifier | None
    timeLimited: bool
    unitDailyUsageCapKey: str


class GameMetadata(TypedDict):
    """The ``/metadata`` response."""

    assetPath: str
    assetSubpath: str
    assetVersion: int
    clientCache: list[ClientCacheEntry]
    config: list[ConfigEntry]
    debugMode: bool
    eadpParameters: EADPParameters | None
    gamedataRevision: str
    latestGamedataVersion: str
    latestLocalizationBundleVersion: str
    latestLocalizationRevision: str
    latestSegmentedContentVersion: str
    monoExtraMemoryAllocationDivisor: int
    qualityData: ClientQualityData | None
    resourceCacheMemoryLimit: int
    serverProperty: list[ServerProperty]
    serverTimestamp: str  # int64
    serverVersion: str
    texFormat: str


class GraduatingTerritoryReward(TypedDict):
    """``GraduatingTerritoryReward`` in the Comlink schema."""

    defendNumber: int
    reward: TerritoryReward | None


class Guild(TypedDict):
    """``Guild`` in the Comlink schema."""

    guildEvents: list[GameEvent]
    inventory: GuildInventory | None
    inviteStatus: list[GuildInviteStatus]
    lastRaidPointsSummary: list[GuildRaidPointsSummary]
    member: list[GuildMember]
    nextChallengesRefresh: str  # int64
    profile: GuildProfile | None
    progress: GuildProgress | None
    raidResult: list[GuildRaidResult]
    raidStatus: list[GuildRaidStatus]
    recentRaidResult: list[GuildRaidResult]
    recentTerritoryBattleResult: list[TerritoryBattleResult]
    recentTerritoryWarResult: list[TerritoryWarResult]
    roomAvailable: list[RoomData]
    stat: list[GuildStat]
    territoryBattleResult: list[TerritoryBattleResult]
    territoryBattleStatus: list[TerritoryBattleStatus]
    territoryWarStatus: list[TerritoryWarStatus]


class GuildBannerColorDef(TypedDict):
    """``GuildBannerColorDef`` in the Comlink schema."""

    backgroundColor: str
    hidden: bool
    id: str
    tintColor: str


class GuildBannerDef(TypedDict):
    """``GuildBannerDef`` in the Comlink schema."""

    color: list[GuildBannerColorDef]
    logo: list[str]
    logoDefinition: list[GuildBannerLogoDef]


class GuildBannerLogoDef(TypedDict):
    """``GuildBannerLogoDef`` in the Comlink schema."""

    hidden: bool
    id: str
    logo: str
    uiLogo: str


class GuildEventTracker(TypedDict):
    """``GuildEventTracker`` in the Comlink schema."""

    completedStars: str  # int64
    definitionId: str
    endTime: str  # int64


class GuildExchangeItem(TypedDict):
    """``GuildExchangeItem`` in the Comlink schema."""

    item: BucketItem | None


class GuildInventory(TypedDict):
    """``GuildInventory`` in the Comlink schema."""

    currencyItem: list[CurrencyItem]
    currentDailyLimit: list[CurrencyItem]


class GuildInviteStatus(TypedDict):
    """``GuildInviteStatus`` in the Comlink schema."""

    expireTime: str  # int64
    guildId: str
    lastActiveTime: str  # int64
    leaderUnit: Unit | None
    playerId: str
    playerLevel: int
    playerName: str
    playerPortraitId: str
    sentTime: str  # int64
    territoryTournamentLeagueId: str
    type: int  # enum GuildInviteType


class GuildLeaderboard(TypedDict):
    """``GuildLeaderboard`` in the Comlink schema."""

    guild: list[GuildProfile]
    leaderboardId: GuildLeaderboardId | None
    resetTimestamp: str  # int64


class GuildLeaderboardId(TypedDict):
    """``GuildLeaderboardId`` in the Comlink schema."""

    defId: str
    leaderboardType: int  # enum GuildLeaderboardType
    monthOffset: int


class GuildLeaderboardResponse(TypedDict):
    """The ``/getGuildLeaderboard`` response."""

    leaderboard: list[GuildLeaderboard]


class GuildMember(TypedDict):
    """``GuildMember`` in the Comlink schema."""

    characterGalacticPower: str  # int64
    galacticPower: str  # int64
    guildJoinTime: str  # int64
    guildXp: int
    lastActivityTime: str  # int64
    leagueId: str
    lifetimeSeasonScore: str  # int64
    memberContribution: list[GuildMemberContribution]
    memberLevel: int  # enum GuildMemberLevel
    nucleusId: str
    playerId: str
    playerLevel: int
    playerName: str
    playerPortrait: str
    playerTitle: str
    seasonStatus: list[SeasonStatus]
    shipGalacticPower: str  # int64


class GuildMemberContribution(TypedDict):
    """``GuildMemberContribution`` in the Comlink schema."""

    currentValue: str  # int64
    lifetimeValue: str  # int64
    type: int  # enum MemberContributionType


class GuildProfile(TypedDict):
    """``GuildProfile`` in the Comlink schema."""

    autoLaunchConfig: GuildRaidLaunchConfig | None
    bannerColorId: str
    bannerLogoId: str
    chatChannelId: str
    enrollmentStatus: int  # enum EnrollmentStatus
    externalMessageKey: str
    guildEventTracker: list[GuildEventTracker]
    guildGalacticPower: str  # int64
    guildGalacticPowerForRequirement: str  # int64
    guildType: str
    id: str
    leaderboardScore: str  # int64
    level: int
    levelRequirement: int
    logoBackground: str
    memberCount: int
    memberMax: int
    messageCriteriaKey: list[str]
    name: str
    raidLaunchConfig: list[GuildRaidLaunchConfig]
    raidWin: int
    rank: int
    singleLaunchConfig: GuildRaidLaunchConfig | None
    trophy: int


class GuildProgress(TypedDict):
    """``GuildProgress`` in the Comlink schema."""

    raidProgress: list[GuildRaidProgress]


class GuildRaid(TypedDict):
    """``GuildRaid`` in the Comlink schema."""

    audioDefeatKey: str
    audioVictoryKey: str
    campaignElementIdentifier: CampaignElementIdentifier | None
    currencyReward: list[str]
    descKey: str
    guildRewardsRequireAttempt: bool
    iconPrefab: str
    id: str
    image: str
    infoImage: str
    legacyRaid: bool
    lockout: GuildRaidLockout | None
    nameKey: str
    portraitIcon: str
    priority: int
    promotionKey: str
    raidSim: GuildRaidSim | None
    squadType: int  # enum SquadType
    summaryKey: str


class GuildRaidConfig(TypedDict):
    """``GuildRaidConfig`` in the Comlink schema."""

    id: str
    raidDuration: str  # int64
    raidType: int  # enum GuildRaidType
    rosterRefresh: GuildRaidRosterRefresh | None
    rosterRefreshType: int  # enum GuildRaidRosterRefreshType


class GuildRaidGlobalConfig(TypedDict):
    """``GuildRaidGlobalConfig`` in the Comlink schema."""

    guildRaidLockout: GuildRaidLockout | None
    lateEntryParticipationLockoutSeconds: str  # int64


class GuildRaidLaunchConfig(TypedDict):
    """``GuildRaidLaunchConfig`` in the Comlink schema."""

    autoLaunch: bool
    autoLaunchImmediately: bool
    autoLaunchTime: str  # int64
    autoSimEnabled: bool
    campaignMissionIdentifier: CampaignElementIdentifier | None
    immediate: bool
    joinPeriodDuration: str  # int64
    raidId: str
    scheduledUtcOffsetSeconds: str  # int64


class GuildRaidLockout(TypedDict):
    """``GuildRaidLockout`` in the Comlink schema."""

    lockoutEndTime: str  # int64
    lockoutStartTime: str  # int64


class GuildRaidPointsSummary(TypedDict):
    """``GuildRaidPointsSummary`` in the Comlink schema."""

    identifier: CampaignElementIdentifier | None
    totalPoints: str  # int64


class GuildRaidProgress(TypedDict):
    """``GuildRaidProgress`` in the Comlink schema."""

    identifier: CampaignElementIdentifier | None
    progress: int  # enum CampaignElementProgress
    winCount: int


class GuildRaidResult(TypedDict):
    """``GuildRaidResult`` in the Comlink schema."""

    cachedRewards: CachedRaidRewards | None
    duration: str  # int64
    encounterProgress: list[str]  # int64
    endTime: str  # int64
    guildRewardScore: str  # int64
    identifier: CampaignElementIdentifier | None
    outcome: int  # enum RaidOutcome
    participationLockoutTime: str  # int64
    progress: float
    raidId: str
    raidMember: list[RaidMember]


class GuildRaidRosterRefresh(TypedDict):
    """``GuildRaidRosterRefresh`` in the Comlink schema."""

    type: str
    value: list[int]


class GuildRaidSim(TypedDict):
    """``GuildRaidSim`` in the Comlink schema."""

    campaignElementIdentifier: CampaignElementIdentifier | None
    requirementId: str
    simReward: list[BucketItem]


class GuildRaidStatus(TypedDict):
    """``GuildRaidStatus`` in the Comlink schema."""

    activateTimeMs: str  # int64
    cachedRewards: CachedRaidRewards | None
    claimedImmediateRewards: list[int]
    currentEncounterPointsScored: int
    eligibleForRewards: bool
    encounterId: str
    exhaustedDatacronId: list[str]
    expireTime: str  # int64
    forbidLateEntry: bool
    guildRewardScore: str  # int64
    hasPlayerParticipated: bool
    identifier: CampaignElementIdentifier | None
    ineligibleMemberId: list[str]
    instanceId: str
    joinPeriodEndTimeMs: str  # int64
    lastEncounterIdPlayerParticipated: str
    opponentUnitState: list[BattleUnitState]
    playerUnitState: list[BattleUnitState]
    raidId: str
    raidMember: list[RaidMember]
    raidState: int  # enum RaidState
    rosterRefreshTime: str  # int64
    tallyEndTime: str  # int64


class GuildSearchResults(TypedDict):
    """The ``/getGuilds`` response."""

    guild: list[GuildProfile]
    includeStarterGuild: bool
    totalRecords: int


class GuildStat(TypedDict):
    """``GuildStat`` in the Comlink schema."""

    id: str
    value: str  # int64


class HelpEntry(TypedDict):
    """``HelpEntry`` in the Comlink schema."""

    id: int  # enum HelpType
    tile: list[HelpTile]


class HelpTile(TypedDict):
    """``HelpTile`` in the Comlink schema."""

    image: str
    textKey: str
    titleKey: str


class LeaderboardData(TypedDict):
    """``LeaderboardData`` in the Comlink schema."""

    id: str
    player: list[LeaderboardPlayer]
    playerStatus: LeaderboardStatus | None


class LeaderboardGuild(TypedDict):
    """``LeaderboardGuild`` in the Comlink schema."""

    bannerColorId: str
    bannerLogoId: str
    guildTypeId: str
    id: str
    name: str


class LeaderboardPlayer(TypedDict):
    """``LeaderboardPlayer`` in the Comlink schema."""

    guild: LeaderboardGuild | None
    id: str
    isFake: bool
    level: int
    name: str
    playerRating: PlayerRating | None
    portrait: str
    power: int
    pvpStatus: LeaderboardStatus | None
    seasonLeagueId: str
    seasonsLifetimeScore: str  # int64
    squadUnit: list[Unit]
    tier: int
    title: str


class LeaderboardResponse(TypedDict):
    """The ``/getLeaderboard`` response."""

    leaderboard: list[LeaderboardData]
    player: list[LeaderboardPlayer]
    playerStatus: LeaderboardStatus | None


class LeaderboardStatus(TypedDict):
    """``LeaderboardStatus`` in the Comlink schema."""

    rank: int
    rankDelta: int
    score: int
    scoreDelta: int
    tier: int


class LeagueDivisionRewardPreview(TypedDict):
    """``LeagueDivisionRewardPreview`` in the Comlink schema."""

    detailedReward: list[BucketItem]
    division: int
    primaryReward: list[BucketItem]


class LightspeedTokenDefinition(TypedDict):
    """``LightspeedTokenDefinition`` in the Comlink schema."""

    actionLinkLookup: list[LookupActionLink]
    applicableUnitDefs: list[str]
    combatType: int  # enum CombatType
    descriptionKey: str
    dismantlingReward: list[BucketItem]
    excludeTag: list[str]
    id: str
    includeTag: list[str]
    lookupMission: list[LookupMission]
    nameKey: str
    raidImmediateLookup: list[LookupMission]
    raidLookup: list[LookupMission]
    releaseEraTag: str
    tokenImage: str
    tokenTierLargeSprite: str
    tokenTierSmallSprite: str
    unitUpgrade: UnitUpgrade | None


class LinkedStoreItem(TypedDict):
    """``LinkedStoreItem`` in the Comlink schema."""

    contextualStoreItem: list[ContextualStoreItem]
    linkId: str
    storeItem: list[str]
    type: int  # enum LinkedStoreItemType


class LoanedEraUnitStatus(TypedDict):
    """``LoanedEraUnitStatus`` in the Comlink schema."""

    appliedOverchargePoints: int
    statGroupStatus: list[EraUnitStatGroupStatus]
    unitBaseId: str


class LoanedUnitEraDefinition(TypedDict):
    """``LoanedUnitEraDefinition`` in the Comlink schema."""

    expireTime: str  # int64
    id: str


class LookupActionLink(TypedDict):
    """``LookupActionLink`` in the Comlink schema."""

    actionLink: ActionLink | None
    deskKey: str


class LookupMission(TypedDict):
    """``LookupMission`` in the Comlink schema."""

    missionIdentifier: CampaignElementIdentifier | None
    requirementId: list[str]


class MandatoryDatacron(TypedDict):
    """``MandatoryDatacron`` in the Comlink schema."""

    minLevel: int
    setId: int
    templateId: str


class MandatoryRosterUnit(TypedDict):
    """``MandatoryRosterUnit`` in the Comlink schema."""

    id: str
    slot: int


class MessageContextData(TypedDict):
    """``MessageContextData`` in the Comlink schema."""

    rewardPreview: list[BucketItem]


class MessageDialog(TypedDict):
    """``MessageDialog`` in the Comlink schema."""

    descKey: str
    titleKey: str


class MissionGrantedAbility(TypedDict):
    """``MissionGrantedAbility`` in the Comlink schema."""

    abilityId: str
    conditionDescKey: str
    modifierData: AbilityModifierData | None
    overlaySpriteName: str
    rankLabelOverrideKey: str
    showInPlatoonView: bool
    targetRuleId: str
    unlockRequirement: Requirement | None
    useOverlayIcon: bool
    zonesToApplyTo: list[str]


class ModRecommendation(TypedDict):
    """``ModRecommendation`` in the Comlink schema."""

    id: str
    primaryStatRecommendation: list[ModRecommendationPrimaryStat]
    secondaryStatRecommendation: list[int]  # enum UnitStat
    setRecommendation: list[ModRecommendationSetBonus]
    tipKey: str


class ModRecommendationPrimaryStat(TypedDict):
    """``ModRecommendationPrimaryStat`` in the Comlink schema."""

    slot: int  # enum StatModSlot
    stat: list[int]  # enum UnitStat


class ModRecommendationSetBonus(TypedDict):
    """``ModRecommendationSetBonus`` in the Comlink schema."""

    modSetId: str
    quantity: int


class ModifierItem(TypedDict):
    """``ModifierItem`` in the Comlink schema."""

    category: str
    id: str
    materialType: int  # enum MaterialType
    type: int  # enum ItemType


class ModifierLocation(TypedDict):
    """``ModifierLocation`` in the Comlink schema."""

    identifier: str
    type: int  # enum ModifierLocationType


class MysteryBoxDefinition(TypedDict):
    """``MysteryBoxDefinition`` in the Comlink schema."""

    descKey: str
    detailsDescKey: str
    detailsTitleKey: str
    iconTextKey: str
    id: str
    previewItem: list[BucketItem]
    showPrimaryRewards: bool
    texture: str
    titleKey: str


class MysteryStatModDefinition(TypedDict):
    """``MysteryStatModDefinition`` in the Comlink schema."""

    descKey: str
    id: str
    maxRarity: int  # enum Rarity
    maxTier: int  # enum StatModTier
    minRarity: int  # enum Rarity
    minTier: int  # enum StatModTier
    setId: str
    slot: list[int]  # enum StatModSlot
    slotOld: int  # enum StatModSlot


class OverchargeConfig(TypedDict):
    """``OverchargeConfig`` in the Comlink schema."""

    maxPoints: int
    overchargeId: str
    recommendation: list[OverchargeRecommendation]


class OverchargeDefinition(TypedDict):
    """``OverchargeDefinition`` in the Comlink schema."""

    id: str
    levelsPerTierTableId: str
    statGroupId: list[str]


class OverchargePointMissionLookupItem(TypedDict):
    """``OverchargePointMissionLookupItem`` in the Comlink schema."""

    actionLinkLookup: list[LookupActionLink]
    missionLookup: list[LookupMission]
    raidImmediateLookup: list[LookupMission]
    raidLookup: list[LookupMission]


class OverchargeRecommendation(TypedDict):
    """``OverchargeRecommendation`` in the Comlink schema."""

    statGroupId: list[str]
    unitId: str


class OverchargeStatGroup(TypedDict):
    """``OverchargeStatGroup`` in the Comlink schema."""

    icon: str
    id: str
    nameKey: str
    tier: list[OverchargeStatGroupTier]


class OverchargeStatGroupTier(TypedDict):
    """``OverchargeStatGroupTier`` in the Comlink schema."""

    levelCost: int
    statProgression: StatProgression | None


class PersistentVfx(TypedDict):
    """``PersistentVfx`` in the Comlink schema."""

    id: str
    lineOverride: str
    prefab: str
    priority: int


class PersistentVfxReference(TypedDict):
    """``PersistentVfxReference`` in the Comlink schema."""

    id: str


class PlayerArenaProfile(TypedDict):
    """The ``/playerArena`` response."""

    allyCode: str  # int64
    level: int
    lifetimeSeasonScore: str  # int64
    localTimeZoneOffsetMinutes: int
    name: str
    nucleusId: str
    playerId: str
    playerRating: PlayerRating | None
    pvpProfile: list[PlayerPvpProfile]


class PlayerPortrait(TypedDict):
    """``PlayerPortrait`` in the Comlink schema."""

    id: str


class PlayerPortraitDefinition(TypedDict):
    """``PlayerPortraitDefinition`` in the Comlink schema."""

    descKey: str
    hidden: bool
    icon: str
    id: str
    nameKey: str
    obtainable: bool


class PlayerProfile(TypedDict):
    """The ``/player`` response."""

    allyCode: str  # int64
    datacron: list[Datacron]
    eraArenaProfile: EraArenaPlayerProfile | None
    eraStatusId: str
    eraUnitStatus: list[EraUnitStatus]
    guildBannerColor: str
    guildBannerLogo: str
    guildId: str
    guildLogoBackground: str
    guildName: str
    guildTypeId: str
    lastActivityTime: str  # int64
    level: int
    lifetimeSeasonScore: str  # int64
    loanedEraUnitStatus: list[LoanedEraUnitStatus]
    loanedUnitEraLevel: int
    localTimeZoneOffsetMinutes: int
    name: str
    nucleusId: str
    overchargePoints: int
    playerId: str
    playerRating: PlayerRating | None
    profileStat: list[PlayerProfileStat]
    pvpProfile: list[PlayerPvpProfile]
    rosterUnit: list[Unit]
    seasonStatus: list[SeasonStatus]
    selectedPlayerPortrait: PlayerPortrait | None
    selectedPlayerTitle: PlayerTitle | None
    unlockedPlayerPortrait: list[PlayerPortrait]
    unlockedPlayerTitle: list[PlayerTitle]


class PlayerProfileStat(TypedDict):
    """``PlayerProfileStat`` in the Comlink schema."""

    index: int
    nameKey: str
    value: str  # int64
    versionKey: str


class PlayerPvpProfile(TypedDict):
    """``PlayerPvpProfile`` in the Comlink schema."""

    eventId: str
    rank: int
    squad: Squad | None
    tab: int  # enum PlayerProfileTab


class PlayerRankStatus(TypedDict):
    """``PlayerRankStatus`` in the Comlink schema."""

    divisionId: int
    leagueId: str


class PlayerRating(TypedDict):
    """``PlayerRating`` in the Comlink schema."""

    playerRankStatus: PlayerRankStatus | None
    playerSkillRating: PlayerSkillRating | None


class PlayerSkillRating(TypedDict):
    """``PlayerSkillRating`` in the Comlink schema."""

    skillRating: int


class PlayerTitle(TypedDict):
    """``PlayerTitle`` in the Comlink schema."""

    id: str


class PlayerTitleDefinition(TypedDict):
    """``PlayerTitleDefinition`` in the Comlink schema."""

    descKey: str
    hidden: bool
    id: str
    nameKey: str
    obtainable: bool
    shortDescKey: str


class PointAtElement(TypedDict):
    """``PointAtElement`` in the Comlink schema."""

    bartenderTexture: str
    clamp: bool
    delaySeconds: float
    elementId: str
    imageHeight: int
    imageOffsetX: int
    imageOffsetY: int
    imageSource: str
    imageWidth: int
    offsetX: int
    offsetY: int
    pointerType: int  # enum PointerType
    rotation: float
    rotationBehavior: int  # enum PointAtRotationBehavior
    scrimBlocking: bool
    scrimVisible: bool
    showArrow: bool
    showBartender: bool
    showHighlight: bool
    showText: bool
    tapDismiss: bool
    textOffsetAnchor: str
    textOffsetX: int
    textOffsetY: int
    update: bool


class Position(TypedDict):
    """``Position`` in the Comlink schema."""

    x: str
    y: str
    z: str


class PowerUpBundle(TypedDict):
    """``PowerUpBundle`` in the Comlink schema."""

    autoSelectTier: bool
    id: str
    targetGearTier: int  # enum UnitTier
    targetLevel: int


class QuestBlockDefinition(TypedDict):
    """``QuestBlockDefinition`` in the Comlink schema."""

    headlineQuestCompleteRequirement: int
    headlineReward: BucketItem | None
    id: str
    questPreview: list[QuestPreview]
    title: str


class QuestPreview(TypedDict):
    """``QuestPreview`` in the Comlink schema."""

    challengeId: str
    unlockTime: str  # int64


class RaidAbilityOverride(TypedDict):
    """``RaidAbilityOverride`` in the Comlink schema."""

    abilityId: str
    icon: str
    locKey: str
    targetRuleId: str


class RaidBlackboardPointSource(TypedDict):
    """``RaidBlackboardPointSource`` in the Comlink schema."""

    id: str
    locKey: str


class RaidMember(TypedDict):
    """``RaidMember`` in the Comlink schema."""

    memberAttempt: int
    memberProgress: str  # int64
    memberRank: int
    playerId: str


class RaidModifier(TypedDict):
    """``RaidModifier`` in the Comlink schema."""

    abilityOverride: list[RaidAbilityOverride]
    descKey: str
    grantedAbility: list[MissionGrantedAbility]
    overrideRelicTier: int  # enum RelicTier
    requiredRelicTier: int  # enum RelicTier
    requiredUnitTier: int  # enum UnitTier
    scoreMultiplierUnscaled: str  # int64


class RaidPointsStructure(TypedDict):
    """``RaidPointsStructure`` in the Comlink schema."""

    blackboardPointSource: list[RaidBlackboardPointSource]
    modifier: list[RaidModifier]


class RankRewardPreview(TypedDict):
    """``RankRewardPreview`` in the Comlink schema."""

    detailedReward: list[BucketItem]
    primaryReward: list[BucketItem]
    rankEnd: int
    rankStart: int


class Recipe(TypedDict):
    """``Recipe`` in the Comlink schema."""

    craftRequirement: Requirement | None
    descKey: str
    id: str
    ingredients: list[BucketItem]
    requiredEraLevel: int
    result: BucketItem | None
    type: int  # enum RecipeType
    unlockLevel: int
    viewRequirement: Requirement | None


class RecommendedSquad(TypedDict):
    """``RecommendedSquad`` in the Comlink schema."""

    actionLink: ActionLink | None
    descriptionKey: str
    hideRequirement: Requirement | None
    id: str
    name: str
    showRequirement: Requirement | None
    thumbnail: str
    unitDefId: list[str]


class Relic(TypedDict):
    """``Relic`` in the Comlink schema."""

    currentTier: int  # enum RelicTier


class RelicDefinition(TypedDict):
    """``RelicDefinition`` in the Comlink schema."""

    alignmentColorOverride: str
    nameKey: str
    relicTierDefinitionId: list[str]
    texture: str
    upgradeTableId: str


class RelicTierDefinition(TypedDict):
    """``RelicTierDefinition`` in the Comlink schema."""

    id: str
    relicStatTable: str
    stat: StatDef | None
    tier: int  # enum RelicTier


class RepeatableMilestone(TypedDict):
    """``RepeatableMilestone`` in the Comlink schema."""

    pointInterval: int
    reward: BucketItem | None


class Requirement(TypedDict):
    """``Requirement`` in the Comlink schema."""

    descKey: str
    evalType: int  # enum EvaluationType
    id: str
    requirementItem: list[RequirementItem]


class RequirementItem(TypedDict):
    """``RequirementItem`` in the Comlink schema."""

    dateParam: str  # int64
    id: str
    locKey: str
    negate: bool
    rosterUnitType: int  # enum RosterUnitType
    type: int  # enum RequirementType
    value: int


class RoomData(TypedDict):
    """``RoomData`` in the Comlink schema."""

    creationTime: str  # int64
    name: str
    ownerId: str
    roomId: str
    topic: str
    type: int  # enum RoomType


class SaveSquadConfig(TypedDict):
    """``SaveSquadConfig`` in the Comlink schema."""

    descKey: str
    id: str
    tournamentMapDefinitionId: str


class ScaleItemModifier(TypedDict):
    """``ScaleItemModifier`` in the Comlink schema."""

    scale: int
    target: list[ModifierItem]


class SeasonDefinition(TypedDict):
    """``SeasonDefinition`` in the Comlink schema."""

    divisionSkillBoundary: list[SeasonDivisionSkillBoundary]
    id: str
    minimumBannerSeasonRewardThreshold: int
    nameKey: str
    seasonDivisionReference: list[SeasonDivisionReference]
    seasonLeagueReference: list[SeasonLeagueReference]
    seasonRewardTableId: str


class SeasonDivisionDefinition(TypedDict):
    """``SeasonDivisionDefinition`` in the Comlink schema."""

    id: int
    minPower: int
    nameKey: str


class SeasonDivisionReference(TypedDict):
    """``SeasonDivisionReference`` in the Comlink schema."""

    id: int


class SeasonDivisionSkillBoundary(TypedDict):
    """``SeasonDivisionSkillBoundary`` in the Comlink schema."""

    divisionId: int
    leagueId: str
    minSkill: int


class SeasonLeagueDefinition(TypedDict):
    """``SeasonLeagueDefinition`` in the Comlink schema."""

    icon: str
    id: str
    nameKey: str
    portraitFrame: str
    rank: int
    sprite: str


class SeasonLeagueReference(TypedDict):
    """``SeasonLeagueReference`` in the Comlink schema."""

    definitionId: str
    promoteCondition: int
    promoteConditionTable: str
    promoteSystem: int  # enum SeasonLeaguePromoteSystem
    rewardPreview: list[LeagueDivisionRewardPreview]


class SeasonRewardTable(TypedDict):
    """``SeasonRewardTable`` in the Comlink schema."""

    id: str
    row: list[SeasonRewardTableRow]


class SeasonRewardTableKey(TypedDict):
    """``SeasonRewardTableKey`` in the Comlink schema."""

    division: int
    league: int
    rank: int


class SeasonRewardTableRow(TypedDict):
    """``SeasonRewardTableRow`` in the Comlink schema."""

    detailedReward: list[BucketItem]
    key: SeasonRewardTableKey | None
    primaryReward: list[BucketItem]


class SeasonStatus(TypedDict):
    """``SeasonStatus`` in the Comlink schema."""

    division: int
    endTime: str  # int64
    eventInstanceId: str
    joinTime: str  # int64
    league: str
    losses: int
    rank: int
    remove: bool
    seasonId: str
    seasonPoints: int
    wins: int


class SegmentedContent(TypedDict):
    """``SegmentedContent`` in the Comlink schema."""

    segments: list[ContentSegment]


class SegmentedContentResponse(TypedDict):
    """The ``/getSegmentedContent`` response."""

    content: SegmentedContent | None


class ServerProperty(TypedDict):
    """``ServerProperty`` in the Comlink schema."""

    key: str
    value: str


class Skill(TypedDict):
    """``Skill`` in the Comlink schema."""

    id: str
    tier: int


class SkillDefinition(TypedDict):
    """``SkillDefinition`` in the Comlink schema."""

    abilityReference: str
    iconKey: str
    id: str
    isZeta: bool
    nameKey: str
    omicronMode: int  # enum OmicronMode
    skillType: int  # enum SkillType
    tier: list[SkillTierDefinition]


class SkillDefinitionReference(TypedDict):
    """``SkillDefinitionReference`` in the Comlink schema."""

    requiredRarity: int  # enum Rarity
    requiredRelicTier: int  # enum RelicTier
    requiredTier: int  # enum UnitTier
    skillId: str


class SkillTierDefinition(TypedDict):
    """``SkillTierDefinition`` in the Comlink schema."""

    isOmicronTier: bool
    isZetaTier: bool
    powerOverrideTag: str
    recipeId: str
    requiredUnitLevel: int
    requiredUnitRarity: int  # enum Rarity
    requiredUnitRelicTier: int  # enum RelicTier
    requiredUnitTier: int  # enum UnitTier


class SkillUpgrade(TypedDict):
    """``SkillUpgrade`` in the Comlink schema."""

    id: str
    tier: int
    unlocked: bool


class SocialStatus(TypedDict):
    """``SocialStatus`` in the Comlink schema."""

    chatIcons: list[SocialStatusIcon]
    chatPortraits: list[SocialStatusPortrait]
    chatTitles: list[SocialStatusTitle]
    guildColor: list[SocialStatusGuildBannerColor]
    guildLogo: list[SocialStatusGuildBannerLogo]


class SocialStatusGuildBannerColor(TypedDict):
    """``SocialStatusGuildBannerColor`` in the Comlink schema."""

    guildBannerColorId: str
    id: int


class SocialStatusGuildBannerLogo(TypedDict):
    """``SocialStatusGuildBannerLogo`` in the Comlink schema."""

    guildBannerLogoId: str
    id: int


class SocialStatusIcon(TypedDict):
    """``SocialStatusIcon`` in the Comlink schema."""

    id: int
    texture: str


class SocialStatusPortrait(TypedDict):
    """``SocialStatusPortrait`` in the Comlink schema."""

    id: int
    playerPortraitId: str


class SocialStatusTitle(TypedDict):
    """``SocialStatusTitle`` in the Comlink schema."""

    id: int
    playerTitleId: str


class Squad(TypedDict):
    """``Squad`` in the Comlink schema."""

    cell: list[SquadCell]
    datacron: DatacronBattleStat | None
    expireTime: str  # int64
    lastSaveTime: str  # int64
    squadType: int  # enum SquadType
    supportInheritFromDefinitionId: str
    targetingSetId: str
    targetingTactic: int  # enum BattleTargetingTactic


class SquadCell(TypedDict):
    """``SquadCell`` in the Comlink schema."""

    cellIndex: int
    crewBattleStat: list[UnitBattleStat]
    forcedUnitEraLevel: int
    inheritFromDefinitionId: str
    messageReticle: str
    overkillItem: bool
    progressItem: bool
    selectable: bool
    squadUnitType: int  # enum SquadUnitType
    unitBattleStat: UnitBattleStat | None
    unitDefId: str
    unitId: str
    unitState: BattleUnitState | None


class StarterGuildDef(TypedDict):
    """``StarterGuildDef`` in the Comlink schema."""

    allowedRaidCampaignId: list[str]
    allowedRaidId: list[str]
    bannerColorId: str
    bannerLogoId: str
    externalMessageKey: str
    guildType: str
    messageKey: str
    nameKey: str
    subNameKey: str


class Stat(TypedDict):
    """``Stat`` in the Comlink schema."""

    scalar: str  # int64
    statValueDecimal: str  # int64
    uiDisplayOverrideValue: str  # int64
    unitStatId: int  # enum UnitStat
    unscaledDecimalValue: str  # int64


class StatDef(TypedDict):
    """``StatDef`` in the Comlink schema."""

    stat: list[Stat]


class StatMod(TypedDict):
    """``StatMod`` in the Comlink schema."""

    bonusQuantity: int
    convertedItem: BucketItem | None
    definitionId: str
    id: str
    level: int
    levelCost: CurrencyItem | None
    locked: bool
    primaryStat: StatModStat | None
    removeCost: CurrencyItem | None
    rerolledCount: int
    secondaryStat: list[StatModStat]
    sellValue: CurrencyItem | None
    tier: int  # enum StatModTier
    xp: int


class StatModDefinition(TypedDict):
    """``StatModDefinition`` in the Comlink schema."""

    actionLinkLookup: list[LookupActionLink]
    descKey: str
    id: str
    levelTableId: str
    missionLookup: list[LookupMission]
    nameKey: str
    overclockRecipeTableId: str
    promotionId: str
    promotionRecipeId: str
    raidImmediateLookup: list[LookupMission]
    raidLookup: list[LookupMission]
    rarity: int  # enum Rarity
    rerollCapTableId: str
    setId: str
    slot: int  # enum StatModSlot
    tierUpRecipeTableId: str


class StatModSetBonus(TypedDict):
    """``StatModSetBonus`` in the Comlink schema."""

    abilityId: list[str]
    stat: Stat | None


class StatModSetDefinition(TypedDict):
    """``StatModSetDefinition`` in the Comlink schema."""

    completeBonus: StatModSetBonus | None
    icon: str
    id: str
    maxLevelBonus: StatModSetBonus | None
    name: str
    overclockBonus: StatModSetBonus | None
    setCount: int


class StatModStat(TypedDict):
    """``StatModStat`` in the Comlink schema."""

    roll: list[str]
    stat: Stat | None
    statRollerBoundsMax: str  # int64
    statRollerBoundsMin: str  # int64
    statRolls: int
    unscaledRollValue: list[str]  # int64


class StatProgression(TypedDict):
    """``StatProgression`` in the Comlink schema."""

    id: str
    operation: int  # enum OperationType
    stat: StatDef | None


class StatValueRange(TypedDict):
    """``StatValueRange`` in the Comlink schema."""

    battleStat: int  # enum BattleUnitStateStat
    max: StatValueRangeNumber | None
    min: StatValueRangeNumber | None
    stat: int  # enum UnitStat


class StatValueRangeNumber(TypedDict):
    """``StatValueRangeNumber`` in the Comlink schema."""

    inclusive: bool
    value: int


class StorePromoDialog(TypedDict):
    """``StorePromoDialog`` in the Comlink schema."""

    buttonKey: str
    descriptionTexture: str
    showPrice: bool
    storeItemId: str


class SummonStatTable(TypedDict):
    """``SummonStatTable`` in the Comlink schema."""

    rarity: int  # enum Rarity
    statTable: str


class SystemModifier(TypedDict):
    """``SystemModifier`` in the Comlink schema."""

    actionLink: ActionLink | None
    additionalItemModifier: AdditionalItemModifier | None
    descKey: str
    id: str
    location: list[ModifierLocation]
    scaleItemModifier: ScaleItemModifier | None


class Table(TypedDict):
    """``Table`` in the Comlink schema."""

    id: str
    row: list[TableRow]


class TableRow(TypedDict):
    """``TableRow`` in the Comlink schema."""

    key: str
    value: str


class TagTier(TypedDict):
    """``TagTier`` in the Comlink schema."""

    tag: str
    tier: int


class TargetedStat(TypedDict):
    """``TargetedStat`` in the Comlink schema."""

    stat: Stat | None
    targetRuleId: str


class TargetingSet(TypedDict):
    """``TargetingSet`` in the Comlink schema."""

    id: str
    weight: list[TargetingWeight]


class TargetingWeight(TypedDict):
    """``TargetingWeight`` in the Comlink schema."""

    param: str
    type: str
    valueDecimal: int


class TerritoryBattleConflictZoneDefinition(TypedDict):
    """``TerritoryBattleConflictZoneDefinition`` in the Comlink schema."""

    alternateChaseIcon: bool
    combatType: int  # enum CombatType
    conflictImage: str
    flipChaseIconX: bool
    flipChaseIconY: bool
    forceAlignment: int  # enum ForceAlignment
    isBonus: bool
    isNewestBonusZone: bool
    territoryBattleZoneUnitType: int  # enum TerritoryBattleZoneUnitType
    victoryPointRewards: list[TerritoryRewardBracket]
    zoneDefinition: TerritoryZoneDefinition | None


class TerritoryBattleDefinition(TypedDict):
    """``TerritoryBattleDefinition`` in the Comlink schema."""

    bonusZoneDefinition: list[TerritoryBonusZoneDefinition]
    commandNotificationCooldownDuration: int
    conflictZoneDefinition: list[TerritoryBattleConflictZoneDefinition]
    covertZoneDefinition: list[TerritoryCovertZoneDefinition]
    descriptionKey: str
    detailImage: str
    dynamicDescription: list[DynamicDescription]
    environmentNameKey: str
    environmentPrefab: str
    forceAlignment: int  # enum ForceAlignment
    grantedAbilities: list[MissionGrantedAbility]
    iconPrefab: str
    id: str
    infoImage: str
    localNotifications: list[TerritoryLocalNote]
    minMemberLevelForCommandingGuild: int  # enum GuildMemberLevel
    minimapPrefab: str
    nameKey: str
    prefabName: str
    rankRewardPreview: list[RankRewardPreview]
    reconZoneDefinition: list[TerritoryReconZoneDefinition]
    roundCount: int
    roundDuration: str  # int64
    roundTallyDuration: int
    searchImage: str
    statCategory: list[TerritoryMapStatCategory]
    strikeZoneDefinition: list[TerritoryStrikeZoneDefinition]
    territoryBattleVersion_3: bool
    territoryCategory: str


class TerritoryBattlePlayerStatus(TypedDict):
    """``TerritoryBattlePlayerStatus`` in the Comlink schema."""

    datacronStatus: list[TerritoryPlayerDatacronStatus]
    unitStatus: list[TerritoryPlayerUnitStatus]
    zoneStatus: list[TerritoryPlayerZoneStatus]


class TerritoryBattleResult(TypedDict):
    """``TerritoryBattleResult`` in the Comlink schema."""

    definitionId: str
    endTime: str  # int64
    finalStat: list[TerritoryMapStat]
    instanceId: str
    startTime: str  # int64
    totalStars: str  # int64


class TerritoryBattleStatus(TypedDict):
    """``TerritoryBattleStatus`` in the Comlink schema."""

    channelId: str
    conflictZoneStatus: list[TerritoryConflictZoneStatus]
    covertZoneStatus: list[TerritoryCovertZoneStatus]
    currentRound: int
    currentRoundEndTime: str  # int64
    currentStat: list[TerritoryMapStat]
    definitionId: str
    instanceId: str
    lastCommandNotificationTime: str  # int64
    mapCompletedEarly: bool
    playerStatus: TerritoryBattlePlayerStatus | None
    reconZoneStatus: list[TerritoryReconZoneStatus]
    selected: bool
    strikeZoneStatus: list[TerritoryStrikeZoneStatus]


class TerritoryBonusZoneDefinition(TypedDict):
    """``TerritoryBonusZoneDefinition`` in the Comlink schema."""

    linkedBonusConflictId: str
    zoneDefinition: TerritoryZoneDefinition | None


class TerritoryConflictZoneStatus(TypedDict):
    """``TerritoryConflictZoneStatus`` in the Comlink schema."""

    zoneStatus: TerritoryZoneStatus | None


class TerritoryCovertZoneDefinition(TypedDict):
    """``TerritoryCovertZoneDefinition`` in the Comlink schema."""

    campaignElementIdentifier: CampaignElementIdentifier | None
    combatType: int  # enum CombatType
    disableRewardOnMap: bool
    victoryReward: list[BucketItem]
    zoneDefinition: TerritoryZoneDefinition | None


class TerritoryCovertZoneStatus(TypedDict):
    """``TerritoryCovertZoneStatus`` in the Comlink schema."""

    playersParticipated: int
    successfulAttempts: int
    zoneStatus: TerritoryZoneStatus | None


class TerritoryGuildProfile(TypedDict):
    """``TerritoryGuildProfile`` in the Comlink schema."""

    bannerColorId: str
    bannerLogoId: str
    guildGalacticPower: str  # int64
    id: str
    logoBackground: str
    name: str


class TerritoryLocalNote(TypedDict):
    """``TerritoryLocalNote`` in the Comlink schema."""

    finalMatchOnly: bool
    messageKey: str
    optedIn: bool
    perSubPhaseRoundEnd: bool
    phase: int  # enum TerritoryMapPhase
    phaseTimeOffsetSeconds: int
    titleKey: str


class TerritoryMapStat(TypedDict):
    """``TerritoryMapStat`` in the Comlink schema."""

    mapStatId: str
    playerStat: list[TerritoryPlayerStat]


class TerritoryMapStatCategory(TypedDict):
    """``TerritoryMapStatCategory`` in the Comlink schema."""

    id: str
    nameKey: str


class TerritoryPlayerDatacronStatus(TypedDict):
    """``TerritoryPlayerDatacronStatus`` in the Comlink schema."""

    datacronId: str
    deployedZoneId: str


class TerritoryPlayerStat(TypedDict):
    """``TerritoryPlayerStat`` in the Comlink schema."""

    covertZoneResult: list[TerritoryStatCovertZoneResult]
    memberId: str
    score: str  # int64


class TerritoryPlayerUnitStatus(TypedDict):
    """``TerritoryPlayerUnitStatus`` in the Comlink schema."""

    deployedZoneId: str
    unitId: str


class TerritoryPlayerZoneStatus(TypedDict):
    """``TerritoryPlayerZoneStatus`` in the Comlink schema."""

    attempt: int
    zoneId: str


class TerritoryReconPlatoonDefinition(TypedDict):
    """``TerritoryReconPlatoonDefinition`` in the Comlink schema."""

    id: str
    nameKey: str
    reward: TerritoryReward | None
    squad: list[TerritoryReconSquadDefinition]


class TerritoryReconSquadDefinition(TypedDict):
    """``TerritoryReconSquadDefinition`` in the Comlink schema."""

    id: str
    nameKey: str


class TerritoryReconZoneDefinition(TypedDict):
    """``TerritoryReconZoneDefinition`` in the Comlink schema."""

    abilityImage: str
    abilityLongDescKey: str
    abilityShortDescKey: str
    combatType: int  # enum CombatType
    goalDescKey: str
    goalImage: str
    grantedAbilities: list[MissionGrantedAbility]
    platoonDefinition: list[TerritoryReconPlatoonDefinition]
    rewardDescKey: str
    strategicAbilities: list[MissionGrantedAbility]
    subTitleKey: str
    territoryBattleZoneUnitType: int  # enum TerritoryBattleZoneUnitType
    unitRarity: int  # enum Rarity
    unitRelicTier: int  # enum RelicTier
    zoneDefinition: TerritoryZoneDefinition | None


class TerritoryReconZonePlatoon(TypedDict):
    """``TerritoryReconZonePlatoon`` in the Comlink schema."""

    id: str
    squad: list[TerritoryReconZoneSquad]


class TerritoryReconZoneSquad(TypedDict):
    """``TerritoryReconZoneSquad`` in the Comlink schema."""

    id: str
    unit: list[TerritoryReconZoneUnit]


class TerritoryReconZoneStatus(TypedDict):
    """``TerritoryReconZoneStatus`` in the Comlink schema."""

    platoon: list[TerritoryReconZonePlatoon]
    zoneStatus: TerritoryZoneStatus | None


class TerritoryReconZoneUnit(TypedDict):
    """``TerritoryReconZoneUnit`` in the Comlink schema."""

    level: int
    memberId: str
    tier: int  # enum UnitTier
    unitIdentifier: str
    unitRelicTier: int  # enum RelicTier


class TerritoryReward(TypedDict):
    """``TerritoryReward`` in the Comlink schema."""

    rewardId: str
    type: int  # enum TerritoryRewardType
    value: str  # int64


class TerritoryRewardBracket(TypedDict):
    """``TerritoryRewardBracket`` in the Comlink schema."""

    galacticScoreRequirement: str  # int64
    reward: TerritoryReward | None
    victoryPointReward: int


class TerritoryStatCovertZoneResult(TypedDict):
    """``TerritoryStatCovertZoneResult`` in the Comlink schema."""

    covertZoneId: str
    result: int  # enum TerritoryCovertMissionResult


class TerritoryStrikeZoneDefinition(TypedDict):
    """``TerritoryStrikeZoneDefinition`` in the Comlink schema."""

    campaignElementIdentifier: CampaignElementIdentifier | None
    combatType: int  # enum CombatType
    encounterRewardTableId: str
    zoneDefinition: TerritoryZoneDefinition | None


class TerritoryStrikeZoneStatus(TypedDict):
    """``TerritoryStrikeZoneStatus`` in the Comlink schema."""

    playersParticipated: int
    zoneStatus: TerritoryZoneStatus | None


class TerritoryTournamentConflictZoneDefinition(TypedDict):
    """``TerritoryTournamentConflictZoneDefinition`` in the Comlink schema."""

    combatType: int  # enum CombatType
    victoryPointRewards: list[TerritoryRewardBracket]
    zoneDefinition: TerritoryZoneDefinition | None


class TerritoryTournamentDailyRewardTable(TypedDict):
    """``TerritoryTournamentDailyRewardTable`` in the Comlink schema."""

    row: list[TerritoryTournamentDailyRewardTableRow]


class TerritoryTournamentDailyRewardTableRow(TypedDict):
    """``TerritoryTournamentDailyRewardTableRow`` in the Comlink schema."""

    detailedReward: list[BucketItem]
    division: int
    league: int
    primaryReward: list[BucketItem]


class TerritoryTournamentDefinition(TypedDict):
    """``TerritoryTournamentDefinition`` in the Comlink schema."""

    completeRankRewardPreview: list[RankRewardPreview]
    conflictZoneDefinition: list[TerritoryTournamentConflictZoneDefinition]
    defensiveCharacterDeployWarningThreshold: float
    defensiveShipDeployWarningThreshold: float
    descriptionKey: str
    detailImage: str
    duelZoneDefinition: list[TerritoryTournamentDuelZoneDefinition]
    dynamicDescription: list[DynamicDescription]
    grantedAbilities: list[MissionGrantedAbility]
    iconPrefab: str
    id: str
    localNotifications: list[TerritoryLocalNote]
    matchCount: int
    matchmakingDuration: int
    minimapPrefab: str
    minimumBannerEventRewardThreshold: int
    minimumBannerRoundRewardThreshold: int
    nameKey: str
    noJoinDuration: int
    prefabName: str
    restrictSetupDuringAttackPhase: bool
    roundCount: int
    roundRewardPreview: list[RankRewardPreview]
    roundSeasonRewardTableId: str
    roundTallyDuration: int
    savedSquadConfigId: str
    seasonPointsPerBannerPercent: int
    territoryCategory: str


class TerritoryTournamentDivisionDefinition(TypedDict):
    """``TerritoryTournamentDivisionDefinition`` in the Comlink schema."""

    icon: str
    id: int
    nameKey: str


class TerritoryTournamentDuelZoneDefinition(TypedDict):
    """``TerritoryTournamentDuelZoneDefinition`` in the Comlink schema."""

    battleEnvironments: list[Environment]
    defenseEntryCategoryAllowed: EntryCategoryAllowed | None
    duelDetail: str
    duelImage: str
    duelRequirement: str
    entryCategoryAllowed: EntryCategoryAllowed | None
    pointStructure: TerritoryWarPointStructure | None
    saveSquadZoneNumber: int
    zoneDefinition: TerritoryZoneDefinition | None


class TerritoryTournamentLeagueDefinition(TypedDict):
    """``TerritoryTournamentLeagueDefinition`` in the Comlink schema."""

    blankIcon: str
    icon: str
    id: str
    nameKey: str
    portraitFrame: str
    rank: int
    sprite: str


class TerritoryWarConflictZoneDefinition(TypedDict):
    """``TerritoryWarConflictZoneDefinition`` in the Comlink schema."""

    battleEnvironments: list[Environment]
    combatType: int  # enum CombatType
    completeZoneReward: TerritoryReward | None
    completeZoneRewardPerDefensiveSquad: TerritoryReward | None
    conflictDetail: str
    conflictImage: str
    conflictRequirement: str
    defenseEntryCategoryAllowed: EntryCategoryAllowed | None
    deployDefensiveSquadReward: TerritoryReward | None
    entryCategoryAllowed: EntryCategoryAllowed | None
    offensiveWinReward: TerritoryReward | None
    pointStructure: TerritoryWarPointStructure | None
    zoneDefinition: TerritoryZoneDefinition | None


class TerritoryWarConflictZoneStatus(TypedDict):
    """``TerritoryWarConflictZoneStatus`` in the Comlink schema."""

    defeatedSquadCount: int
    squadCapacity: int
    squadCount: int
    warSquad: list[TerritoryWarSquad]
    zoneStatus: TerritoryZoneStatus | None


class TerritoryWarDefinition(TypedDict):
    """``TerritoryWarDefinition`` in the Comlink schema."""

    commandNotificationCooldownDuration: int
    defaultCharacterBattleEnvironments: list[Environment]
    defaultShipBattleEnvironments: list[Environment]
    defensiveCharacterDeployWarningThreshold: float
    defensiveShipDeployWarningThreshold: float
    descriptionKey: str
    detailImage: str
    dynamicDescription: list[DynamicDescription]
    firstRewardPreview: list[RankRewardPreview]
    grantedAbilities: list[MissionGrantedAbility]
    hideLeaderboard: bool
    iconPrefab: str
    id: str
    joinEventActionCapKey: str
    leaderboardKey: str
    localNotifications: list[TerritoryLocalNote]
    mapTypeNameKey: str
    matchmakingDuration: int
    maxParticipants: int
    minMemberLevelForCommandingGuild: int  # enum GuildMemberLevel
    minMemberLevelForReportingOpponent: int  # enum GuildMemberLevel
    minParticipants: int
    minPlayerScoreRequirement: int
    minScoreRequirement: str  # int64
    minimapPrefab: str
    nameKey: str
    prefabName: str
    reconZoneDefinition: list[TerritoryReconZoneDefinition]
    restrictSetupDuringAttackPhase: bool
    rewardStructure: int  # enum TerritoryRewardStructure
    roundCount: int
    roundTallyDuration: int
    secondRewardPreview: list[RankRewardPreview]
    setupDuration: int
    showTimerOnEvent: bool
    statCategory: list[TerritoryMapStatCategory]
    terrainPrefabName: str
    uniqueJoinId: str
    warConflictZoneDefinition: list[TerritoryWarConflictZoneDefinition]


class TerritoryWarGuildStatus(TypedDict):
    """``TerritoryWarGuildStatus`` in the Comlink schema."""

    conflictStatus: list[TerritoryWarConflictZoneStatus]
    profile: TerritoryGuildProfile | None
    reconStatus: list[TerritoryReconZoneStatus]


class TerritoryWarParticipant(TypedDict):
    """``TerritoryWarParticipant`` in the Comlink schema."""

    eligible: bool
    joinTime: str  # int64
    memberId: str
    power: int


class TerritoryWarPlayerStatus(TypedDict):
    """``TerritoryWarPlayerStatus`` in the Comlink schema."""

    datacronRoster: list[DatacronBattleStat]
    datacronStatus: list[TerritoryPlayerDatacronStatus]
    unitStatus: list[TerritoryPlayerUnitStatus]
    warRoster: list[UnitBattleStat]


class TerritoryWarPointStructure(TypedDict):
    """``TerritoryWarPointStructure`` in the Comlink schema."""

    completeZoneReward: TerritoryReward | None
    completeZoneRewardPerDefensiveSquad: TerritoryReward | None
    defendDefeatBonus: list[GraduatingTerritoryReward]
    deployDefensiveSquadReward: TerritoryReward | None
    emptySquadSlotBonus: TerritoryReward | None
    enemyDefeatedBonus: TerritoryReward | None
    firstAttackBonus: TerritoryReward | None
    fullHealthUnitBonus: TerritoryReward | None
    fullProtectionUnitBonus: TerritoryReward | None
    offensiveWinReward: TerritoryReward | None
    survivingSquadUnitBonus: TerritoryReward | None


class TerritoryWarResult(TypedDict):
    """``TerritoryWarResult`` in the Comlink schema."""

    endTimeSeconds: str  # int64
    opponentGuildProfile: TerritoryGuildProfile | None
    opponentScore: str  # int64
    power: int
    score: str  # int64
    startTime: str  # int64
    territoryWarId: str


class TerritoryWarSquad(TypedDict):
    """``TerritoryWarSquad`` in the Comlink schema."""

    crewInfo: list[UnitTierSummary]
    lockName: str
    playerId: str
    playerName: str
    power: int
    squad: Squad | None
    squadId: str
    squadStatus: int  # enum TerritoryWarSquadStatus
    successfulDefends: int


class TerritoryWarStatus(TypedDict):
    """``TerritoryWarStatus`` in the Comlink schema."""

    awayGuild: TerritoryWarGuildStatus | None
    channelId: str
    currentRound: int
    currentRoundEndTime: str  # int64
    currentStat: list[TerritoryMapStat]
    definitionId: str
    excludedFromWar: bool
    hasReportedEnemyGuild: bool
    homeGuild: TerritoryWarGuildStatus | None
    instanceId: str
    lastCommandNotificationTime: str  # int64
    mapCompletedEarly: bool
    optedInMember: list[TerritoryWarParticipant]
    optedInMemberId: list[str]
    playerStatus: TerritoryWarPlayerStatus | None


class TerritoryZoneDefinition(TypedDict):
    """``TerritoryZoneDefinition`` in the Comlink schema."""

    descriptionKey: str
    detailViewIconOverrideName: str
    grantedAbilities: list[MissionGrantedAbility]
    linkedConflictId: str
    mapIconOverrideName: str
    maxAttemptsAllowed: int
    maxUnitCountPerPlayer: int
    nameKey: str
    prefabName: str
    unlockRequirement: Requirement | None
    zoneId: str


class TerritoryZoneStatus(TypedDict):
    """``TerritoryZoneStatus`` in the Comlink schema."""

    channelId: str
    commandMessage: str
    commandState: int  # enum TerritoryZoneCommandState
    score: str  # int64
    zoneId: str
    zoneState: int  # enum TerritoryZoneState


class TimeZoneChangeConfig(TypedDict):
    """``TimeZoneChangeConfig`` in the Comlink schema."""

    allowedChangesLocKey: str
    allowedChangesPerPeriod: int
    allowedChangesResetLocKey: str
    maxTimeZoneChangeHoursExclusive: int
    timeZoneChangeCooldownId: str
    timeZoneDefinition: list[TimeZoneDefinition]


class TimeZoneDefinition(TypedDict):
    """``TimeZoneDefinition`` in the Comlink schema."""

    primary: bool
    timeZoneOffsetMinutes: int


class Unit(TypedDict):
    """``Unit`` in the Comlink schema."""

    currentLevel: int
    currentRarity: int  # enum Rarity
    currentTier: int  # enum UnitTier
    currentXp: int
    definitionId: str
    equipment: list[EquipmentSlot]
    equippedStatMod: list[StatMod]
    equippedStatModOld: list[str]
    id: str
    promotionRecipeReference: str
    purchasedAbilityId: list[str]
    relic: Relic | None
    skill: list[Skill]
    unitStat: StatDef | None


class UnitBattleStat(TypedDict):
    """``UnitBattleStat`` in the Comlink schema."""

    actionCountMax: int
    actionCountMin: int
    battleStat: StatDef | None
    enableLeaderAbility: bool
    equipment: list[EquipmentSlot]
    eraLevel: int
    level: int
    overrideAllStatsMultiplier: float
    overrideAllStatsTable: str
    overrideStatMultiplier: list[Stat]
    purchasedAbilityId: list[str]
    skill: list[Skill]
    skipStatsOverwrite: bool
    statGroupStatus: list[EraUnitStatGroupStatus]
    statMod: list[StatMod]
    threatLevelOverride: int  # enum ThreatLevel
    tier: int  # enum UnitTier
    unitDefId: str
    unitId: str
    unitRelicTier: int  # enum RelicTier


class UnitDef(TypedDict):
    """``UnitDef`` in the Comlink schema."""

    actionCountMax: int
    actionCountMin: int
    associatedEventId: str
    baseId: str
    basePower: int
    baseStat: StatDef | None
    basicAttack: Ability | None
    basicAttackRef: AbilityReference | None
    battlePortraitNameKey: str
    battlePortraitPrefab: str
    battlePortraitTexture: str
    big: bool
    capitalUnlockKey: str
    categoryId: list[str]
    combatType: int  # enum CombatType
    commandCost: int
    creationRecipeReference: str
    crew: list[CrewMember]
    crewContributionTableId: str
    descKey: str
    effectIconPriorityOverride: list[str]
    eraThumbnailName: str
    exampleSquad: list[RecommendedSquad]
    featuredEndTime: str  # int64
    forceAlignment: int  # enum ForceAlignment
    grantStartTime: str  # int64
    hideInTurnOrder: bool
    id: str
    leaderAbility: Ability | None
    leaderAbilityRef: AbilityReference | None
    legend: bool
    limitBreak: list[Ability]
    limitBreakRef: list[AbilityReference]
    loanedUnit: bool
    maxLevelOverride: int
    maxRarity: int  # enum Rarity
    modRecommendation: list[UnitModRecommendation]
    nameKey: str
    obtainable: bool
    obtainableTime: str  # int64
    primaryStat: str
    primaryUnitStat: int  # enum UnitStat
    promotionRecipeReference: str
    rarity: int  # enum Rarity
    relicDefinition: RelicDefinition | None
    requireUltimateUnlock: bool
    skillReference: list[SkillDefinitionReference]
    squadPositionPriority: int
    statProgressionId: str
    summonStatTable: list[SummonStatTable]
    threatLevel: int  # enum ThreatLevel
    thumbImageTurnOrder: str
    thumbnailName: str
    trainingCostMultiplierOverride: int
    trainingXpWorthBaseValueOverride: int
    uniqueAbility: list[Ability]
    uniqueAbilityRef: list[AbilityReference]
    unitClass: int  # enum UnitClass
    unitPrefab: str
    unitTier: list[UnitTierDef]
    xpTableId: str


class UnitDefPreview(TypedDict):
    """``UnitDefPreview`` in the Comlink schema."""

    basicAttackRef: AbilityReference | None
    id: str
    limitBreakRef: list[AbilityReference]
    nameKey: str
    thumbnailName: str
    uniqueAbilityRef: list[AbilityReference]


class UnitGuideDefinition(TypedDict):
    """``UnitGuideDefinition`` in the Comlink schema."""

    actionLink: str
    actionLinkImage: str
    activityId: str
    additionalActivationRequirementId: str
    bannerImage: str
    bannerImageSubtextKey: str
    campaignElementIdentifier: CampaignElementIdentifier | None
    characterRecommendedEntryCategory: EntryCategoryAllowed | None
    descriptionKey: str
    displayEnabled: bool
    featured: bool
    galacticLegend: bool
    hiddenUnitCount: int
    inPreview: bool
    overrideTexture: str
    previewArtImage: str
    recommendationRequirementId: str
    shipRecommendedEntryCategory: EntryCategoryAllowed | None
    subtitleKey: str
    titleKey: str
    type: int  # enum UnitGuideActivityType
    unitBaseId: str
    unitStagePrefab: str
    upcomingEventKey: str


class UnitGuideLayout(TypedDict):
    """``UnitGuideLayout`` in the Comlink schema."""

    id: str
    layoutTier: list[UnitGuideLayoutTier]
    tabTitleKey: str


class UnitGuideLayoutLine(TypedDict):
    """``UnitGuideLayoutLine`` in the Comlink schema."""

    unitGuideId: list[str]


class UnitGuideLayoutTier(TypedDict):
    """``UnitGuideLayoutTier`` in the Comlink schema."""

    layoutLine: list[UnitGuideLayoutLine]
    subtitleKey: str
    titleKey: str


class UnitModRecommendation(TypedDict):
    """``UnitModRecommendation`` in the Comlink schema."""

    recommendationSetId: str
    unitTier: int  # enum UnitTier


class UnitReplacement(TypedDict):
    """``UnitReplacement`` in the Comlink schema."""

    replacementUnitId: str
    sourceUnitId: str


class UnitTierDef(TypedDict):
    """``UnitTierDef`` in the Comlink schema."""

    baseStat: StatDef | None
    equipmentSet: list[str]
    tier: int  # enum UnitTier


class UnitTierSummary(TypedDict):
    """``UnitTierSummary`` in the Comlink schema."""

    baseId: str
    tier: int  # enum UnitTier
    unitRelicTier: int  # enum RelicTier


class UnitUpgrade(TypedDict):
    """``UnitUpgrade`` in the Comlink schema."""

    abilityDescriptiveTagSkillTier: list[TagTier]
    basicSkillTier: int
    excludeOmicronSkills: bool
    excludeZetaSkills: bool
    id: str
    leaderSkillTier: int
    level: int
    rarity: int  # enum Rarity
    relicTier: int  # enum RelicTier
    skillOverride: list[SkillUpgrade]
    skillTier: int
    specialSkillTier: int
    tier: int  # enum UnitTier
    uniqueSkillTier: int


class UnlockAnnouncementDefinition(TypedDict):
    """``UnlockAnnouncementDefinition`` in the Comlink schema."""

    feature: str
    interval: int
    messageKey: str
    startOffset: int


class WarBracketDef(TypedDict):
    """``WarBracketDef`` in the Comlink schema."""

    max: int
    min: int
    node: list[WarNodeDef]


class WarDef(TypedDict):
    """``WarDef`` in the Comlink schema."""

    bracket: list[WarBracketDef]
    dailyResetCapKey: str
    difficulty: int  # enum CampaignNodeDifficulty
    id: str
    node: list[WarNodeDef]
    type: int  # enum CombatType


class WarNodeDef(TypedDict):
    """``WarNodeDef`` in the Comlink schema."""

    combatType: int  # enum CombatType
    id: str
    position: Position | None
    type: int  # enum WarNodeType


class XpTable(TypedDict):
    """``XpTable`` in the Comlink schema."""

    id: str
    row: list[XpTableRow]


class XpTableRow(TypedDict):
    """``XpTableRow`` in the Comlink schema."""

    index: int
    xp: int
