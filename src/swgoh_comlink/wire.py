# coding=utf-8
# GENERATED from the Comlink OpenAPI spec 0.41.1 by .github/scripts/gen_types.py. Do not edit: rerun the generator.
"""Response shapes as ``TypedDict``s, keyed exactly as Comlink sends them.

These describe the dictionaries the clients already return; they add no runtime cost and no dependency.
They hold for the default ``enums=False``: with ``enums=True`` Comlink sends each ``enum`` value's name
as a string instead, and the clients' return type is ``dict[str, Any]``.

A value marked ``int64`` is a 64-bit integer that Comlink sends as a string. A nullable value is one
Comlink sends as ``null`` when it is unset.

* ``/player`` -> :class:`PlayerProfile`
* ``/guild``  -> :class:`Guild`
"""

from __future__ import annotations

from typing import Any, NotRequired, TypedDict

__all__ = [
    "ActionLink",
    "AdditionalItemModifier",
    "BattleUnitAbilityState",
    "BattleUnitState",
    "BucketItem",
    "CachedRaidRewards",
    "CampaignElementIdentifier",
    "CantinaCharacterDialog",
    "CharacterDialog",
    "ContextualMessage",
    "ContextualMessageGroup",
    "CurrencyItem",
    "Datacron",
    "DatacronAffix",
    "DatacronBattleStat",
    "EntryCategoryAllowed",
    "Environment",
    "EquipmentSlot",
    "EraUnitStatus",
    "Feat",
    "GameEvent",
    "GameEventInstance",
    "Guild",
    "GuildEventTracker",
    "GuildInventory",
    "GuildInviteStatus",
    "GuildMember",
    "GuildMemberContribution",
    "GuildProfile",
    "GuildProgress",
    "GuildRaidLaunchConfig",
    "GuildRaidPointsSummary",
    "GuildRaidProgress",
    "GuildRaidResult",
    "GuildRaidStatus",
    "GuildStat",
    "MandatoryDatacron",
    "MandatoryRosterUnit",
    "ModifierItem",
    "ModifierLocation",
    "PlayerPortrait",
    "PlayerProfile",
    "PlayerProfileStat",
    "PlayerPvpProfile",
    "PlayerRankStatus",
    "PlayerRating",
    "PlayerSkillRating",
    "PlayerTitle",
    "PointAtElement",
    "RaidMember",
    "RankRewardPreview",
    "Relic",
    "Requirement",
    "RequirementItem",
    "RoomData",
    "ScaleItemModifier",
    "SeasonStatus",
    "Skill",
    "Squad",
    "SquadCell",
    "Stat",
    "StatDef",
    "StatMod",
    "StatModStat",
    "StorePromoDialog",
    "SystemModifier",
    "TerritoryBattlePlayerStatus",
    "TerritoryBattleResult",
    "TerritoryBattleStatus",
    "TerritoryConflictZoneStatus",
    "TerritoryCovertZoneStatus",
    "TerritoryGuildProfile",
    "TerritoryMapStat",
    "TerritoryPlayerDatacronStatus",
    "TerritoryPlayerStat",
    "TerritoryPlayerUnitStatus",
    "TerritoryPlayerZoneStatus",
    "TerritoryReconZonePlatoon",
    "TerritoryReconZoneSquad",
    "TerritoryReconZoneStatus",
    "TerritoryReconZoneUnit",
    "TerritoryStatCovertZoneResult",
    "TerritoryStrikeZoneStatus",
    "TerritoryWarConflictZoneStatus",
    "TerritoryWarGuildStatus",
    "TerritoryWarParticipant",
    "TerritoryWarPlayerStatus",
    "TerritoryWarResult",
    "TerritoryWarSquad",
    "TerritoryWarStatus",
    "TerritoryZoneStatus",
    "Unit",
    "UnitBattleStat",
    "UnitTierSummary",
]


class ActionLink(TypedDict):
    """``ActionLink`` in the Comlink schema."""

    link: str
    type: int  # enum ActionLinkType


class AdditionalItemModifier(TypedDict):
    """``AdditionalItemModifier`` in the Comlink schema."""

    addedItem: list[BucketItem]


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


class CampaignElementIdentifier(TypedDict):
    """``CampaignElementIdentifier`` in the Comlink schema."""

    campaignId: str
    campaignMapId: str
    campaignMissionId: str
    campaignNodeDifficulty: int  # enum CampaignNodeDifficulty
    campaignNodeId: str


class CantinaCharacterDialog(TypedDict):
    """``CantinaCharacterDialog`` in the Comlink schema."""

    texture: str


class CharacterDialog(TypedDict):
    """``CharacterDialog`` in the Comlink schema."""

    animations: list[str]
    audioKey: str
    characterPrefab: str
    layout: str
    useHologramEffect: bool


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


class CurrencyItem(TypedDict):
    """``CurrencyItem`` in the Comlink schema."""

    bonusQuantity: int
    currency: int  # enum CurrencyType
    quantity: str  # int64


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


class DatacronBattleStat(TypedDict):
    """``DatacronBattleStat`` in the Comlink schema."""

    affix: list[DatacronAffix]
    highestTierApplied: int
    id: str
    setId: int
    tag: list[str]
    templateId: str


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


class EquipmentSlot(TypedDict):
    """``EquipmentSlot`` in the Comlink schema."""

    equipmentId: str
    slot: int


class EraUnitStatus(TypedDict):
    """``EraUnitStatus`` in the Comlink schema."""

    eraLevel: int
    unitBaseId: str


class Feat(TypedDict):
    """``Feat`` in the Comlink schema."""

    challengeId: str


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


class GuildEventTracker(TypedDict):
    """``GuildEventTracker`` in the Comlink schema."""

    completedStars: str  # int64
    definitionId: str
    endTime: str  # int64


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
    squadPower: int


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


class GuildStat(TypedDict):
    """``GuildStat`` in the Comlink schema."""

    id: str
    value: str  # int64


class MandatoryDatacron(TypedDict):
    """``MandatoryDatacron`` in the Comlink schema."""

    minLevel: int
    setId: int
    templateId: str


class MandatoryRosterUnit(TypedDict):
    """``MandatoryRosterUnit`` in the Comlink schema."""

    id: str
    slot: int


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


class PlayerPortrait(TypedDict):
    """``PlayerPortrait`` in the Comlink schema."""

    id: str


class PlayerProfile(TypedDict):
    """The ``/player`` response."""

    allyCode: str  # int64
    datacron: list[Datacron]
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
    loanedUnitEraLevel: int
    localTimeZoneOffsetMinutes: int
    name: str
    nucleusId: str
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
    dynamicMessages: NotRequired[list[dict[str, Any]]]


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


class RaidMember(TypedDict):
    """``RaidMember`` in the Comlink schema."""

    memberAttempt: int
    memberProgress: str  # int64
    memberRank: int
    playerId: str


class RankRewardPreview(TypedDict):
    """``RankRewardPreview`` in the Comlink schema."""

    detailedReward: list[BucketItem]
    primaryReward: list[BucketItem]
    rankEnd: int
    rankStart: int


class Relic(TypedDict):
    """``Relic`` in the Comlink schema."""

    currentTier: int  # enum RelicTier


class Requirement(TypedDict):
    """``Requirement`` in the Comlink schema."""

    descKey: str
    evalType: int  # enum EvaluationType
    id: str
    requirementItem: list[RequirementItem]


class RequirementItem(TypedDict):
    """``RequirementItem`` in the Comlink schema."""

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


class ScaleItemModifier(TypedDict):
    """``ScaleItemModifier`` in the Comlink schema."""

    scale: int
    target: list[ModifierItem]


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


class Skill(TypedDict):
    """``Skill`` in the Comlink schema."""

    id: str
    tier: int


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


class StatModStat(TypedDict):
    """``StatModStat`` in the Comlink schema."""

    roll: list[str]
    stat: Stat | None
    statRollerBoundsMax: str  # int64
    statRollerBoundsMin: str  # int64
    statRolls: int
    unscaledRollValue: list[str]  # int64


class StorePromoDialog(TypedDict):
    """``StorePromoDialog`` in the Comlink schema."""

    buttonKey: str
    descriptionTexture: str
    showPrice: bool
    storeItemId: str


class SystemModifier(TypedDict):
    """``SystemModifier`` in the Comlink schema."""

    actionLink: ActionLink | None
    additionalItemModifier: AdditionalItemModifier | None
    descKey: str
    id: str
    location: list[ModifierLocation]
    scaleItemModifier: ScaleItemModifier | None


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


class TerritoryConflictZoneStatus(TypedDict):
    """``TerritoryConflictZoneStatus`` in the Comlink schema."""

    zoneStatus: TerritoryZoneStatus | None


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


class TerritoryMapStat(TypedDict):
    """``TerritoryMapStat`` in the Comlink schema."""

    mapStatId: str
    playerStat: list[TerritoryPlayerStat]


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


class TerritoryStatCovertZoneResult(TypedDict):
    """``TerritoryStatCovertZoneResult`` in the Comlink schema."""

    covertZoneId: str
    result: int  # enum TerritoryCovertMissionResult


class TerritoryStrikeZoneStatus(TypedDict):
    """``TerritoryStrikeZoneStatus`` in the Comlink schema."""

    playersParticipated: int
    zoneStatus: TerritoryZoneStatus | None


class TerritoryWarConflictZoneStatus(TypedDict):
    """``TerritoryWarConflictZoneStatus`` in the Comlink schema."""

    defeatedSquadCount: int
    squadCapacity: int
    squadCount: int
    warSquad: list[TerritoryWarSquad]
    zoneStatus: TerritoryZoneStatus | None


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


class TerritoryZoneStatus(TypedDict):
    """``TerritoryZoneStatus`` in the Comlink schema."""

    channelId: str
    commandMessage: str
    commandState: int  # enum TerritoryZoneCommandState
    score: str  # int64
    zoneId: str
    zoneState: int  # enum TerritoryZoneState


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
    statMod: list[StatMod]
    threatLevelOverride: int  # enum ThreatLevel
    tier: int  # enum UnitTier
    unitDefId: str
    unitId: str
    unitRelicTier: int  # enum RelicTier


class UnitTierSummary(TypedDict):
    """``UnitTierSummary`` in the Comlink schema."""

    baseId: str
    tier: int  # enum UnitTier
    unitRelicTier: int  # enum RelicTier
