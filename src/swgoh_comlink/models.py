# coding=utf-8
# GENERATED from the Comlink OpenAPI spec 0.41.1 by .github/scripts/gen_types.py. Do not edit: rerun the generator.
"""Response shapes as ``msgspec.Struct``s, for the clients' ``decode_as=`` argument.

Importing this module needs the optional ``msgspec`` extra. Each class has the same name as its
``TypedDict`` in :mod:`swgoh_comlink.wire`, with snake_case attributes for the camelCase wire keys.

A key Comlink leaves out decodes to the attribute's default, and a key that is not declared here is
dropped. The classes hold for the default ``enums=False``: decoding an ``enums=True`` response fails
on the first ``enum`` attribute. A value marked ``int64`` is a 64-bit integer that Comlink sends as a
string.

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

import msgspec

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


class _Model(msgspec.Struct, rename="camel"):
    """A response object: camelCase on the wire, unknown keys ignored."""


class _Leaf(msgspec.Struct, rename="camel", gc=False):
    """A response object that holds only scalars, lists of them and other leaves.

    Such an object cannot be part of a reference cycle unless code builds one by assigning to it, so it is
    left out of garbage collection, which makes decoding large responses cheaper.
    """


class Ability(_Leaf):
    """``Ability`` in the Comlink schema."""

    ability_type: int = 0  # enum AbilityType
    ai_params: AbilityAIParams | None = None
    ally_targeting_rule_id: str = ""
    always_display_in_battle_ui: bool = False
    apply_type_tooltip_key: str = ""
    blocked_loc_key: str = ""
    blocking_effect_id: str = ""
    button_location: int = 0  # enum AbilityButtonLocationType
    confirmation_message: MessageDialog | None = None
    cooldown: int = 0
    cooldown_type: int = 0  # enum AbilityCooldownType
    desc_key: str = ""
    descriptive_tag: list[EffectTag] = []
    detail_location: int = 0  # enum UnitDetailsAbilityLocation
    effect_reference: list[EffectReference] = []
    granted_priority: int = 0
    hide_cooldown_description: bool = False
    highlight_when_ready_in_battle_ui: bool = False
    icon: str = ""
    id: str = ""
    interacts_with_tag: list[EffectTag] = []
    name_key: str = ""
    prefab_name: str = ""
    short_desc_key: str = ""
    stacking_line_override: str = ""
    sub_icon: str = ""
    synergy: AbilitySynergy | None = None
    tier: list[AbilityTier] = []
    trigger_condition: list[BattleCondition] = []
    ultimate_charge_required: list[int] = []
    use_as_reinforcement_desc: bool = False
    visual_target: EffectTarget | None = None


class AbilityAIParams(_Leaf):
    """``AbilityAIParams`` in the Comlink schema."""

    preferred_ally_targeting_rule_id: str = ""
    preferred_ally_targeting_rule_id_list: list[str] = []
    preferred_enemy_targeting_rule_id: str = ""
    preferred_enemy_targeting_rule_id_list: list[str] = []
    require_ally_targets: bool = False
    require_enemy_preferred_targets: bool = False


class AbilityDecisionNode(_Leaf):
    """``AbilityDecisionNode`` in the Comlink schema."""

    chance: str = "0"  # int64
    decision_result: AbilityDecisionResult | None = None
    decision_target: int = 0  # enum AbilityDecisionTarget
    decision_type: int = 0  # enum AbilityDecisionType
    negate: bool = False
    param: list[str] = []
    param_modifier: int = 0  # enum AbilityDecisionParamModifier
    target_exclude_self: bool = False


class AbilityDecisionResult(_Leaf):
    """``AbilityDecisionResult`` in the Comlink schema."""

    ally_target_id: list[str] = []
    chosen_ability_tag: str = ""
    decision_result_target: int = 0  # enum AbilityDecisionResultTarget


class AbilityDecisionTree(_Leaf):
    """``AbilityDecisionTree`` in the Comlink schema."""

    ability_decision_node: list[AbilityDecisionNode] = []
    ability_decision_tree_id: str = ""


class AbilityModifierData(_Leaf):
    """``AbilityModifierData`` in the Comlink schema."""

    battle_side: int = 0  # enum EffectTargetBattleSide
    icon: str = ""
    tier_key: str = ""
    tint: str = ""


class AbilityReference(_Leaf):
    """``AbilityReference`` in the Comlink schema."""

    ability_id: str = ""
    inherit_mapping_id: str = ""
    override_always_display_in_battle_ui: bool = False
    override_desc_key: str = ""
    override_icon: str = ""
    override_name_key: str = ""
    power_additive_tag: str = ""
    required_rarity: int = 0  # enum Rarity
    required_relic_tier: int = 0  # enum RelicTier
    required_skill_tier: int = 0
    required_tier: int = 0  # enum UnitTier
    unlock_recipe_id: str = ""


class AbilitySynergy(_Leaf):
    """``AbilitySynergy`` in the Comlink schema."""

    grouped_category_id: list[str] = []
    separate_category_id: list[str] = []


class AbilityTier(_Leaf):
    """``AbilityTier`` in the Comlink schema."""

    blocked_loc_key: str = ""
    blocking_effect_id: str = ""
    cooldown_max_override: int = 0
    desc_key: str = ""
    effect_reference: list[EffectReference] = []
    interacts_with_tag: list[EffectTag] = []
    upgrade_desc_key: str = ""


class ActionLink(_Leaf):
    """``ActionLink`` in the Comlink schema."""

    link: str = ""
    type: int = 0  # enum ActionLinkType


class AdditionalItemModifier(_Leaf):
    """``AdditionalItemModifier`` in the Comlink schema."""

    added_item: list[BucketItem] = []


class ArtifactDefinition(_Leaf):
    """``ArtifactDefinition`` in the Comlink schema."""

    description_key: str = ""
    granted_ability: list[MissionGrantedAbility] = []
    id: str = ""
    name_key: str = ""
    power_level: int = 0
    targeted_stat: list[TargetedStat] = []
    texture: str = ""
    tier_id: str = ""


class ArtifactTierDefinition(_Leaf):
    """``ArtifactTierDefinition`` in the Comlink schema."""

    icon_key: str = ""
    id: str = ""
    name_key: str = ""
    rarity: int = 0  # enum Rarity


class BannerIncrement(_Leaf):
    """``BannerIncrement`` in the Comlink schema."""

    increment_amount: int = 0
    increment_percent: int = 0


class BattleCondition(_Leaf):
    """``BattleCondition`` in the Comlink schema."""

    condition_type: int = 0  # enum ConditionType
    condition_value: str = ""
    priority: int = 0


class BattleDetails(_Leaf):
    """``BattleDetails`` in the Comlink schema."""

    audio_key: str = ""
    auto_battle_enabled: bool = False
    battle_duration_limit: str = "0"  # int64
    battle_encounter: list[CampaignNodeEncounter] = []
    battle_speed_adjustable: bool = False
    combat_type: int = 0  # enum CombatType
    entry_category_allowed: EntryCategoryAllowed | None = None
    granted_ability: list[MissionGrantedAbility] = []
    id: str = ""
    pve_datacron_allowed: bool = False
    retreat_enabled: bool = False


class BattleEnvironment(_Leaf):
    """``BattleEnvironment`` in the Comlink schema."""

    audio_package: list[str] = []
    prefab: str = ""


class BattleUnitAbilityState(_Leaf):
    """``BattleUnitAbilityState`` in the Comlink schema."""

    ability_id: str = ""
    cooldown: int = 0


class BattleUnitState(_Leaf):
    """``BattleUnitState`` in the Comlink schema."""

    ability_state: list[BattleUnitAbilityState] = []
    battle_context_max_shield: str = "0"  # int64
    current_health: str = "0"  # int64
    current_shield: str = "0"  # int64
    has_fled: bool = False
    health_percent: str = ""
    is_commander: bool = False
    is_deployed: bool = False
    is_unscathed: bool = False
    max_health: str = "0"  # int64
    max_shield: str = "0"  # int64
    overkill_damage: str = "0"  # int64
    overkill_item: bool = False
    progress_item: bool = False
    shield_percent: str = ""
    turn_percent: str = ""
    unit_id: str = ""


class BucketItem(_Leaf):
    """``BucketItem`` in the Comlink schema."""

    id: str = ""
    max_quantity: int = 0
    min_quantity: int = 0
    preview_priority: int = 0
    primary_reward: bool = False
    rarity: int = 0  # enum Rarity
    stat_mod: StatMod | None = None
    type: int = 0  # enum ItemType
    unit_level: int = 0
    unit_tier: int = 0  # enum UnitTier


class CachedRaidRewards(_Leaf):
    """``CachedRaidRewards`` in the Comlink schema."""

    immediate_regular_rank_reward_preview: list[RankRewardPreview] = []
    rank_reward_preview: list[RankRewardPreview] = []


class CalendarCategoryDefinition(_Leaf):
    """``CalendarCategoryDefinition`` in the Comlink schema."""

    id: str = ""
    sort_order: int = 0
    text_key: str = ""
    unlimited: bool = False


class CalendarExpiry(_Leaf):
    """``CalendarExpiry`` in the Comlink schema."""

    duration: str = "0"  # int64
    end_time: str = "0"  # int64
    expiry_requirement: Requirement | None = None


class CalendarVisuals(_Leaf):
    """``CalendarVisuals`` in the Comlink schema."""

    background: str = ""
    button: str = ""


class Campaign(_Leaf):
    """``Campaign`` in the Comlink schema."""

    campaign_map: list[CampaignMap] = []
    campaign_type: int = 0  # enum CampaignType
    daily_battle_cap_key: str = ""
    description_key: str = ""
    entry_category_allowed: EntryCategoryAllowed | None = None
    grind_enabled: bool = False
    id: str = ""
    image: str = ""
    name_key: str = ""
    progress: int = 0  # enum CampaignElementProgress
    unlock_requirement_localization_key: str = ""


class CampaignCinematic(_Leaf):
    """``CampaignCinematic`` in the Comlink schema."""

    environment: Environment | None = None
    subsequent_viewing_environment: Environment | None = None
    trigger: CinematicTrigger | None = None


class CampaignElementIdentifier(_Leaf):
    """``CampaignElementIdentifier`` in the Comlink schema."""

    campaign_id: str = ""
    campaign_map_id: str = ""
    campaign_mission_id: str = ""
    campaign_node_difficulty: int = 0  # enum CampaignNodeDifficulty
    campaign_node_id: str = ""


class CampaignMap(_Leaf):
    """``CampaignMap`` in the Comlink schema."""

    campaign_node_difficulty_group: list[CampaignNodeDifficultyGroup] = []
    daily_battle_cap_key: str = ""
    entry_category_allowed: EntryCategoryAllowed | None = None
    entry_ownership_requirement: list[BucketItem] = []
    game_mode_key: str = ""
    grind_enabled: bool = False
    id: str = ""
    is_player_squad_supplied: bool = False
    progress: int = 0  # enum CampaignElementProgress
    unlock_requirement_localization_key: str = ""


class CampaignMissionEnemyPreview(_Leaf):
    """``CampaignMissionEnemyPreview`` in the Comlink schema."""

    base_enemy_item: BucketItem | None = None
    displayed_enemy: bool = False
    enemy_force_alignment: int = 0  # enum ForceAlignment
    enemy_level: int = 0
    enemy_relic_tier: int = 0  # enum RelicTier
    enemy_tier: int = 0  # enum UnitTier
    era_level: int = 0
    era_thumbnail_name: str = ""
    is_galactic_legend: bool = False
    is_ultimate_unlocked: bool = False
    omicron_count: int = 0
    prefab_name: str = ""
    threat_level: int = 0  # enum ThreatLevel
    thumbnail_name: str = ""
    unit_class: int = 0  # enum UnitClass
    zeta_count: int = 0


class CampaignNode(_Leaf):
    """``CampaignNode`` in the Comlink schema."""

    campaign_node_mission: list[CampaignNodeMission] = []
    combat_type: int = 0  # enum CombatType
    cooldown_conditional_override_key: str = ""
    cooldown_key: str = ""
    daily_battle_cap_key: str = ""
    dominant_class: int = 0  # enum UnitClass
    entry_category_allowed: EntryCategoryAllowed | None = None
    first_time_finish_cost: list[BucketItem] = []
    force_alignment: int = 0  # enum ForceAlignment
    grind_enabled: bool = False
    home_prefab: str = ""
    id: str = ""
    is_cannon: bool = False
    name_key: str = ""
    progress: int = 0  # enum CampaignElementProgress
    unlock_requirement_localization_key: str = ""


class CampaignNodeDifficultyGroup(_Leaf):
    """``CampaignNodeDifficultyGroup`` in the Comlink schema."""

    campaign_node: list[CampaignNode] = []
    campaign_node_difficulty: int = 0  # enum CampaignNodeDifficulty
    daily_battle_cap_key: str = ""
    entry_category_allowed: EntryCategoryAllowed | None = None
    grind_enabled: bool = False
    progress: int = 0  # enum CampaignElementProgress
    unlock_requirement_localization_key: str = ""


class CampaignNodeEncounter(_Leaf):
    """``CampaignNodeEncounter`` in the Comlink schema."""

    allow_chance_mechanics: bool = False
    audio_key: str = ""
    audio_victory_key: str = ""
    detail_desc_key: str = ""
    displayable_enemy_id: list[str] = []
    displayable_granted_ability: list[str] = []
    encounter_cinematics: list[CampaignCinematic] = []
    encounter_desc_key: str = ""
    encounter_duration_limit: str = "0"  # int64
    encounter_icon: str = ""
    encounter_icon_position: int = 0
    encounter_id: str = ""
    encounter_message: list[ContextualMessageGroup] = []
    environment: list[Environment] = []
    environment_collection_id: str = ""
    first_time_encounter_message: list[ContextualMessageGroup] = []
    max_deployed_squad_size: int = 0
    points_to_complete: str = "0"  # int64
    raid_progress_color: int = 0  # enum ColorType
    score_to_complete: str = "0"  # int64


class CampaignNodeMission(_Leaf):
    """``CampaignNodeMission`` in the Comlink schema."""

    activate_cost: list[BucketItem] = []
    audio_key: str = ""
    auto_battle_enabled: bool = False
    battle_duration_limit: str = "0"  # int64
    battle_speed_adjustable: bool = False
    battle_support_allowed: bool = False
    campaign_node_encounter: list[CampaignNodeEncounter] = []
    coliseum_point_source: list[str] = []
    combat_type: int = 0  # enum CombatType
    conditional_entry_cost_override: ConditionalBucket | None = None
    conditional_rewards_preview: list[ConditionalBucket] = []
    cooldown_conditional_override_key: str = ""
    cooldown_key: str = ""
    daily_battle_cap_key: str = ""
    desc_key: str = ""
    detail_desc_key: str = ""
    detail_image: str = ""
    dynamic_description: list[DynamicDescription] = []
    enemy_preview: list[BucketItem] = []
    enemy_unit_preview: list[CampaignMissionEnemyPreview] = []
    entry_category_allowed: EntryCategoryAllowed | None = None
    entry_cost_requirement: list[BucketItem] = []
    featured: bool = False
    first_complete_reward_preview: list[BucketItem] = []
    forced_player_squad: ForcedPlayerSquad | None = None
    granted_abilities: list[MissionGrantedAbility] = []
    grind_enabled: bool = False
    group_image: str = ""
    group_name_key: str = ""
    has_forced_ally: bool = False
    holonode_planet_prefab_name: str = ""
    id: str = ""
    immediate_regular_rank_reward_preview: list[RankRewardPreview] = []
    instance_first_complete_reward_preview: list[BucketItem] = []
    max_points_per_attempt: int = 0
    name_key: str = ""
    node_display_item: int = 0  # enum ItemType
    overview_loc_key: str = ""
    player_ability_ref: list[AbilityReference] = []
    position: Position | None = None
    prefab: str = ""
    progress: int = 0  # enum CampaignElementProgress
    pve_datacron_allowed: bool = False
    raid_config_id: str = ""
    raid_points_structure: RaidPointsStructure | None = None
    rank_reward_preview: list[RankRewardPreview] = []
    recommendation_key: str = ""
    recommended_era_level: int = 0
    recommended_gp: int = 0
    recommended_unit_gp: int = 0
    requirement_override_key: str = ""
    retreat_enabled: bool = False
    reward_preview: list[BucketItem] = []
    short_name_key: str = ""
    simmable_override_enabled: bool = False
    unit_replacement: list[UnitReplacement] = []
    unlock_requirement_id: str = ""
    unlock_requirement_localization_key: str = ""
    visibility_requirement_id: str = ""
    volatile_access: bool = False


class CantinaCharacterDialog(_Leaf):
    """``CantinaCharacterDialog`` in the Comlink schema."""

    texture: str = ""


class Category(_Leaf):
    """``Category`` in the Comlink schema."""

    desc_key: str = ""
    id: str = ""
    ui_filter: list[int] = []  # enum CombatType
    visible: bool = False


class Challenge(_Leaf):
    """``Challenge`` in the Comlink schema."""

    action_link_def: ActionLink | None = None
    claim_disabled: bool = False
    claim_disabled_message_key: str = ""
    claim_requirement: Requirement | None = None
    claim_type: int = 0  # enum ChallengeClaimType
    desc_key: str = ""
    desc_parameter_key: list[str] = []
    details_key: str = ""
    hidden_in_main_quests: bool = False
    id: str = ""
    message_group: ContextualMessageGroup | None = None
    name_key: str = ""
    next_challenge_id: str = ""
    platform_achievement_id: str = ""
    priority: int = 0
    reward: list[BucketItem] = []
    reward_desc_key: str = ""
    reward_dialog_key: str = ""
    reward_points: int = 0
    reward_popup_enabled: bool = False
    reward_ratio: float = 0.0
    reward_redirect_to_home: bool = False
    reward_type: int = 0  # enum ChallengeRewardType
    starter_guild_graduation: bool = False
    style_id: str = ""
    task: list[ChallengeTask] = []
    type: int = 0  # enum ChallengeType
    view_requirement: Requirement | None = None


class ChallengeStyle(_Leaf):
    """``ChallengeStyle`` in the Comlink schema."""

    audio_key: str = ""
    button_icon: str = ""
    character_icon: str = ""
    character_name_key: str = ""
    character_reward_icon: str = ""
    complete_key: str = ""
    id: str = ""
    quest_title_key: str = ""


class ChallengeTask(_Leaf):
    """``ChallengeTask`` in the Comlink schema."""

    action_link_def: ActionLink | None = None
    desc_key: str = ""
    hide_toast: bool = False
    id: str = ""
    name_key: str = ""


class CharacterDialog(_Leaf):
    """``CharacterDialog`` in the Comlink schema."""

    animations: list[str] = []
    audio_key: str = ""
    character_prefab: str = ""
    layout: str = ""
    use_hologram_effect: bool = False


class CharacterQuestLine(_Leaf):
    """``CharacterQuestLine`` in the Comlink schema."""

    character_quest_block: list[QuestBlockDefinition] = []
    end_time: str = "0"  # int64
    image: str = ""
    start_time: str = "0"  # int64
    title_key: str = ""
    unit_id: str = ""


class CinematicTrigger(_Leaf):
    """``CinematicTrigger`` in the Comlink schema."""

    trigger_condition: str = ""


class ClientCacheEntry(_Leaf):
    """``ClientCacheEntry`` in the Comlink schema."""

    domain: int = 0  # enum ClientCacheDomain
    version: int = 0


class ClientQualityData(_Leaf):
    """``ClientQualityData`` in the Comlink schema."""

    flag: list[str] = []
    gc_activity_level: int = 0  # enum GcActivityLevel
    memory_level: int = 0  # enum MemoryLevel
    performance_level: int = 0  # enum PerformanceLevel
    vfx_allocation_level: int = 0  # enum VfxAllocationLevel


class ColiseumBossDefinition(_Leaf):
    """``ColiseumBossDefinition`` in the Comlink schema."""

    boss_highlight_text: str = ""
    boss_reward_table: list[ColiseumBossRewardTableDefinition] = []
    cantina_prefab: str = ""
    environment_prefab: str = ""
    identifier: CampaignElementIdentifier | None = None
    long_intro_cinematic: str = ""
    medium_intro_cinematic: str = ""
    short_intro_cinematic: str = ""
    squad_type: int = 0  # enum SquadType
    unit_prefab: str = ""


class ColiseumBossRewardTableDefinition(_Leaf):
    """``ColiseumBossRewardTableDefinition`` in the Comlink schema."""

    boss_progression_reward_preview: list[RankRewardPreview] = []
    boss_progression_reward_table_id: str = ""
    mission_id: str = ""


class ColiseumBossSchedule(_Leaf):
    """``ColiseumBossSchedule`` in the Comlink schema."""

    boss_index: int = 0
    end_time: str = "0"  # int64
    era_day_index: int = 0
    review_time: str = "0"  # int64
    start_time: str = "0"  # int64


class ColiseumDefinition(_Leaf):
    """``ColiseumDefinition`` in the Comlink schema."""

    boss_definition: list[ColiseumBossDefinition] = []
    boss_schedule: list[ColiseumBossSchedule] = []
    daily_rank_reward_preview: list[RankRewardPreview] = []
    daily_rank_reward_table_id: str = ""


class ConditionalBucket(_Leaf):
    """``ConditionalBucket`` in the Comlink schema."""

    bucket_item: list[BucketItem] = []
    requirement_id: str = ""


class ConfigEntry(_Leaf):
    """``ConfigEntry`` in the Comlink schema."""

    key: str = ""
    value: str = ""


class ConquestDefinition(_Leaf):
    """``ConquestDefinition`` in the Comlink schema."""

    chase_character_texture: str = ""
    conquest_difficulty: list[ConquestDifficulty] = []
    conquest_pass_popup_background: str = ""
    conquest_pass_popup_character: str = ""
    consumable_detail: list[ConsumableDetails] = []
    description_key: str = ""
    id: str = ""
    misc_entry: list[ConquestPurchasePassMiscTextEntry] = []
    name_key: str = ""
    stamina_stat_allowlist: str = ""
    visibility: list[ConquestVisibility] = []


class ConquestDifficulty(_Leaf):
    """``ConquestDifficulty`` in the Comlink schema."""

    id: int = 0  # enum CampaignNodeDifficulty
    immediate_rank_reward_preview: list[RankRewardPreview] = []
    min_gp: int = 0
    name_key: str = ""
    premium_immediate_rank_reward_preview: list[RankRewardPreview] = []
    rank_reward_preview: list[RankRewardPreview] = []
    recommended_min_gp: int = 0
    sector: list[ConquestSector] = []


class ConquestMission(_Leaf):
    """``ConquestMission`` in the Comlink schema."""

    battle_details: BattleDetails | None = None
    conditional_rewards_preview: list[ConditionalBucket] = []
    entry_cost_requirement: list[BucketItem] = []
    id: str = ""
    instance_first_complete_reward_preview: list[BucketItem] = []
    recommendation_key: str = ""
    reward_preview: list[BucketItem] = []


class ConquestNode(_Leaf):
    """``ConquestNode`` in the Comlink schema."""

    conquest_completion_node: bool = False
    conquest_mission_id: str = ""
    enemy_unit_preview: list[CampaignMissionEnemyPreview] = []
    finish_sector: bool = False
    id: str = ""
    name_key: str = ""
    style: int = 0  # enum ConquestNodeStyle
    type: int = 0  # enum ConquestNodeType
    unlock_requirement_id: str = ""


class ConquestPurchasePassMiscTextEntry(_Leaf):
    """``ConquestPurchasePassMiscTextEntry`` in the Comlink schema."""

    sprite_name: str = ""
    text_id: str = ""
    type: int = 0  # enum ConquestPurchasePassMiscTextEntryType


class ConquestSector(_Leaf):
    """``ConquestSector`` in the Comlink schema."""

    art_tile: str = ""
    background_prefab_name: str = ""
    environment_title_key: str = ""
    id: str = ""
    node: list[ConquestNode] = []
    prefab_name: str = ""
    title_key: str = ""


class ConquestVisibility(_Leaf):
    """``ConquestVisibility`` in the Comlink schema."""

    distance: int = 0
    type: int = 0  # enum ConquestNodeType


class ConsumableDefinition(_Leaf):
    """``ConsumableDefinition`` in the Comlink schema."""

    active_time_in_seconds: str = "0"  # int64
    consumable_type_id: str = ""
    description_key: str = ""
    effect_icon_key: str = ""
    energy_regen_time_reduction: int = 0
    granted_ability: list[MissionGrantedAbility] = []
    icon_key: str = ""
    id: str = ""
    name_key: str = ""
    stamina_recovery: int = 0
    stamina_regen_time_reduction: int = 0
    targeted_stat: list[TargetedStat] = []
    tier_id: str = ""
    total_battle_use: int = 0


class ConsumableDetails(_Leaf):
    """``ConsumableDetails`` in the Comlink schema."""

    max_count: int = 0
    type_id: str = ""


class ConsumableTierDefinition(_Leaf):
    """``ConsumableTierDefinition`` in the Comlink schema."""

    effect_icon_frame_key: str = ""
    icon_key: str = ""
    id: str = ""
    name_key: str = ""
    rarity: int = 0  # enum Rarity


class ConsumableType(_Leaf):
    """``ConsumableType`` in the Comlink schema."""

    description_key: str = ""
    icon_key: str = ""
    name_key: str = ""
    type_id: str = ""


class ContentSegment(_Leaf):
    """``ContentSegment`` in the Comlink schema."""

    files: list[ContentSegmentFile] = []
    name: str = ""


class ContentSegmentFile(_Leaf):
    """``ContentSegmentFile`` in the Comlink schema."""

    filters: str = ""
    group_id: str = ""
    id: str = ""
    path: str = ""
    size: int = 0


class ContextualMessage(_Leaf):
    """``ContextualMessage`` in the Comlink schema."""

    action_link: str = ""
    action_link_def: ActionLink | None = None
    appear_event: list[str] = []
    can_dismiss_while_hidden: bool = False
    cantina_character_dialog: CantinaCharacterDialog | None = None
    character_dialog: CharacterDialog | None = None
    client_requirement: Requirement | None = None
    dismiss_event: list[str] = []
    ftue_sub_step: int = 0
    hide_event: list[str] = []
    id: str = ""
    message_context_data: MessageContextData | None = None
    next_message_id: str = ""
    next_message_id_decline: str = ""
    point_at: PointAtElement | None = None
    show_exit_button: bool = False
    store_promo_dialog: StorePromoDialog | None = None
    text_key: str = ""
    title_key: str = ""
    type: int = 0  # enum ContextualMessageType


class ContextualMessageGroup(_Leaf):
    """``ContextualMessageGroup`` in the Comlink schema."""

    can_dismiss_while_hidden: bool = False
    end_time: str = "0"  # int64
    group_id: str = ""
    is_ftue: bool = False
    message: list[ContextualMessage] = []
    priority: int = 0
    start_message: str = ""
    start_time: str = "0"  # int64


class ContextualStoreItem(_Leaf):
    """``ContextualStoreItem`` in the Comlink schema."""

    id: str = ""
    store_item_id: list[str] = []


class ConversionItem(_Leaf):
    """``ConversionItem`` in the Comlink schema."""

    id: str = ""
    point_value: int = 0
    type: int = 0  # enum ItemType


class ConversionItemPrioritized(_Leaf):
    """``ConversionItemPrioritized`` in the Comlink schema."""

    item: ConversionItem | None = None
    priority: int = 0


class ConversionSet(_Leaf):
    """``ConversionSet`` in the Comlink schema."""

    consumable: list[ConversionItem] = []
    output: ConversionItemPrioritized | None = None
    surplus: ConversionItem | None = None


class Cooldown(_Leaf):
    """``Cooldown`` in the Comlink schema."""

    id: str = ""
    refresh_cost: BucketItem | None = None


class CraftingMaterialDef(_Leaf):
    """``CraftingMaterialDef`` in the Comlink schema."""

    action_link_lookup: list[LookupActionLink] = []
    desc_key: str = ""
    icon_key: str = ""
    id: str = ""
    lookup_mission: list[LookupMission] = []
    name_key: str = ""
    obtainable_time: str = "0"  # int64
    raid_immediate_lookup: list[LookupMission] = []
    raid_lookup: list[LookupMission] = []
    rarity: int = 0  # enum Rarity
    recipe_id: str = ""
    sell_value: CurrencyItem | None = None
    tier: int = 0  # enum UnitTier
    training_cost: int = 0
    training_cost_max_level: int = 0
    type: int = 0  # enum MaterialType
    unit_def_reference: str = ""
    xp_value: int = 0


class CrewMember(_Leaf):
    """``CrewMember`` in the Comlink schema."""

    skill_reference: list[SkillDefinitionReference] = []
    skillless_crew_ability_id: str = ""
    slot: int = 0
    unit_id: str = ""


class CurrencyItem(_Leaf):
    """``CurrencyItem`` in the Comlink schema."""

    bonus_quantity: int = 0
    currency: int = 0  # enum CurrencyType
    quantity: str = "0"  # int64


class DailyActionCap(_Leaf):
    """``DailyActionCap`` in the Comlink schema."""

    id: str = ""
    max_actions: int = 0
    purchase_cost: list[BucketItem] = []
    unlimited_purchases: bool = False


class DailyLoginRewardDefinition(_Leaf):
    """``DailyLoginRewardDefinition`` in the Comlink schema."""

    catch_up: int = 0  # enum CalendarCatchUp
    catchup_cost: BucketItem | None = None
    category: str = ""
    completion_behavior: int = 0  # enum CalendarCompletionBehavior
    default_bucket_item: BucketItem | None = None
    delay_first_reward: bool = False
    expiry: CalendarExpiry | None = None
    icon: str = ""
    id: str = ""
    message: str = ""
    missed_consequence: int = 0  # enum CalendarMissedConsequence
    monthly: bool = False
    reset_time_offset: str = "0"  # int64
    reward: list[BucketItem] = []
    title: str = ""
    use_server_reset_time: bool = False
    visual_override: CalendarVisuals | None = None


class Datacron(_Leaf):
    """``Datacron`` in the Comlink schema."""

    affix: list[DatacronAffix] = []
    focused: bool = False
    id: str = ""
    locked: bool = False
    reroll_count: int = 0
    reroll_index: int = 0
    reroll_option: list[DatacronAffix] = []
    set_id: int = 0
    tag: list[str] = []
    template_id: str = ""


class DatacronAffix(_Leaf):
    """``DatacronAffix`` in the Comlink schema."""

    ability_id: str = ""
    required_relic_tier: int = 0  # enum RelicTier
    required_unit_tier: int = 0  # enum UnitTier
    scope_icon: str = ""
    stat_type: int = 0  # enum UnitStat
    stat_value: str = "0"  # int64
    tag: list[str] = []
    target_rule: str = ""


class DatacronAffixTemplate(_Leaf):
    """``DatacronAffixTemplate`` in the Comlink schema."""

    ability_id: str = ""
    max_tier: int = 0
    min_tier: int = 0
    scope_icon: str = ""
    stat_type: int = 0  # enum UnitStat
    stat_value_max: str = "0"  # int64
    stat_value_min: str = "0"  # int64
    tag: list[str] = []
    target_rule: str = ""


class DatacronAffixTemplateSet(_Leaf):
    """``DatacronAffixTemplateSet`` in the Comlink schema."""

    affix: list[DatacronAffixTemplate] = []
    id: str = ""


class DatacronBattleStat(_Leaf):
    """``DatacronBattleStat`` in the Comlink schema."""

    affix: list[DatacronAffix] = []
    highest_tier_applied: int = 0
    id: str = ""
    set_id: int = 0
    tag: list[str] = []
    template_id: str = ""


class DatacronHelpEntry(_Leaf):
    """``DatacronHelpEntry`` in the Comlink schema."""

    body: str = ""
    title: str = ""


class DatacronSet(_Leaf):
    """``DatacronSet`` in the Comlink schema."""

    detail_prefab: str = ""
    display_name: str = ""
    expiration_time_ms: str = "0"  # int64
    focused_tier: list[DatacronSetTier] = []
    icon: str = ""
    id: int = 0
    set_material: list[DatacronSetMaterial] = []
    tier: list[DatacronSetTier] = []


class DatacronSetMaterial(_Leaf):
    """``DatacronSetMaterial`` in the Comlink schema."""

    dust_grant_recipe_id: str = ""
    material_id: str = ""
    quantity_per_dust_grant: int = 0


class DatacronSetTier(_Leaf):
    """``DatacronSetTier`` in the Comlink schema."""

    dust_grant_recipe_id: str = ""
    id: int = 0
    reroll_cost_recipe_id: list[str] = []
    scope_identifier: int = 0  # enum DatacronScopeIdentifier
    upgrade_cost_recipe_id: str = ""


class DatacronTemplate(_Leaf):
    """``DatacronTemplate`` in the Comlink schema."""

    allow_reroll: bool = False
    fixed_tag: list[str] = []
    focused: bool = False
    focused_icon: str = ""
    focused_prefab: str = ""
    id: str = ""
    initial_tiers: int = 0
    max_rerolls: int = 0
    reference_template_id: str = ""
    set_id: int = 0
    tier: list[DatacronTemplateTier] = []


class DatacronTemplateTier(_Leaf):
    """``DatacronTemplateTier`` in the Comlink schema."""

    affix_template_set_id: list[str] = []
    id: int = 0
    initial_affix_template_set_ids: list[str] = []
    override_scope_identifier: int = 0  # enum DatacronScopeIdentifier
    override_upgrade_cost_recipe_id: str = ""
    required_relic_tier: int = 0  # enum RelicTier
    required_unit_tier: int = 0  # enum UnitTier


class DynamicDescription(_Leaf):
    """``DynamicDescription`` in the Comlink schema."""

    ability_description_key: str = ""
    ability_name_key: str = ""
    ability_texture: str = ""
    background_override_sprite: str = ""
    description_type: int = 0  # enum DynamicDescriptionType
    header_key: str = ""
    margin_left: int = 0
    text_alignment: int = 0  # enum DynamicDescriptionTextAlignmentType
    text_column: list[DynamicDescriptionTextColumn] = []
    text_key: str = ""
    unit_name_key: str = ""
    unit_texture: str = ""


class DynamicDescriptionTextColumn(_Leaf):
    """``DynamicDescriptionTextColumn`` in the Comlink schema."""

    body_alignment: int = 0  # enum DynamicDescriptionTextAlignmentType
    body_key: str = ""
    header_key: str = ""
    tag: str = ""


class EADPParameters(_Leaf):
    """``EADPParameters`` in the Comlink schema."""

    ea_mobile_client_id: str = ""
    eadp_achievement_code: str = ""
    eadp_allowed_crypt_key: str = ""
    eadp_base_url: str = ""
    eadp_base_url_client: str = ""
    eadp_client_id: str = ""
    eadp_client_secret: str = ""
    eadp_commerce_group_name: str = ""
    eadp_content_id: str = ""
    eadp_encrypt_seed: str = ""
    eadp_ens_api_key: str = ""
    eadp_ens_api_secret: str = ""
    eadp_ens_game_id: str = ""
    eadp_env: str = ""
    eadp_multiplayer_id: str = ""
    eadp_product_id: str = ""
    eadp_sell_id: str = ""
    eadp_title: str = ""
    eadp_title_id: str = ""
    eadp_um_client_id: str = ""
    eadp_windows_achievement_code: str = ""
    eadp_windows_commerce_group_name: str = ""
    eadp_windows_content_id: str = ""
    eadp_windows_encrypt_seed: str = ""
    eadp_windows_multiplayer_id: str = ""
    eadp_windows_title: str = ""


class Effect(_Leaf):
    """``Effect`` in the Comlink schema."""

    additive_amount_decimal: str = "0"  # int64
    apply_effect_enabled: bool = False
    apply_effect_label: str = ""
    apply_type: int = 0  # enum EffectApplyType
    blackboard_compare_name: str = ""
    blackboard_name: str = ""
    chance: int = 0
    context_index: list[int] = []
    context_multiplier_decimal: int = 0
    damage_type: int = 0  # enum EffectDamageType
    descriptive_tag: list[EffectTag] = []
    effect_definition: list[Effect] = []
    effect_reference: list[EffectReference] = []
    effected_tag: list[EffectTag] = []
    expiration_condition: list[BattleCondition] = []
    expire_on_application: bool = False
    icon_color: str = ""
    id: str = ""
    ignore_damage_animation: bool = False
    infinite_cycle_effect: list[str] = []
    max_bonus_moves: int = 0
    multiplier_amount_decimal: int = 0
    param: list[str] = []
    persistent_icon: str = ""
    persistent_icon_groupable: bool = False
    persistent_icon_overlay: str = ""
    persistent_icon_priority: int = 0
    persistent_loc_key: str = ""
    persistent_vfx_reference: PersistentVfxReference | None = None
    replace_table_id: str = ""
    result_variance_decimal: int = 0
    stacking_line_override: str = ""
    summon_count: int = 0
    summon_effect: list[Effect] = []
    summon_enable_initial_vfx: bool = False
    summon_era_level: int = 0
    summon_id: str = ""
    summon_level: int = 0
    summon_marker_index: int = 0
    summon_rarity: int = 0  # enum Rarity
    summon_squad_increase: int = 0
    summon_tier: int = 0  # enum UnitTier
    target: list[EffectTarget] = []
    trigger_condition: list[BattleCondition] = []
    trigger_on_application: bool = False
    triggered_loc_key: str = ""
    triggered_vfx: str = ""
    type: int = 0  # enum EffectType


class EffectReference(_Leaf):
    """``EffectReference`` in the Comlink schema."""

    context_index: list[int] = []
    id: str = ""
    max_bonus_move: int = 0


class EffectTag(_Leaf):
    """``EffectTag`` in the Comlink schema."""

    exclude: bool = False
    tag: str = ""


class EffectTagCriteria(_Leaf):
    """``EffectTagCriteria`` in the Comlink schema."""

    exclude: bool = False
    tag: str = ""


class EffectTarget(_Leaf):
    """``EffectTarget`` in the Comlink schema."""

    active_effect_tag_criteria: list[EffectTagCriteria] = []
    battle_deployment_state: int = 0  # enum BattleDeploymentState
    battle_side: int = 0  # enum EffectTargetBattleSide
    category: EffectTargetCategoryCriteria | None = None
    exclude_selected_target: bool = False
    exclude_self: bool = False
    force_alignment: list[int] = []  # enum ForceAlignment
    health_state: int = 0  # enum UnitHealthState
    id: str = ""
    required_active_effect_tag_criteria: list[EffectTagCriteria] = []
    required_category: EffectTargetCategoryCriteria | None = None
    stat_value: list[StatValueRange] = []
    unit_class: list[int] = []  # enum UnitClass
    unit_select: int = 0  # enum EffectTargetUnitSelect


class EffectTargetCategory(_Leaf):
    """``EffectTargetCategory`` in the Comlink schema."""

    category_id: str = ""
    exclude: bool = False


class EffectTargetCategoryCriteria(_Leaf):
    """``EffectTargetCategoryCriteria`` in the Comlink schema."""

    category: list[EffectTargetCategory] = []
    category_id: list[str] = []
    exclude: bool = False


class EnergyRewardDefinition(_Leaf):
    """``EnergyRewardDefinition`` in the Comlink schema."""

    claimable_desc_key: str = ""
    claimable_title_key: str = ""
    energy_type: int = 0  # enum EnergyType
    instance: list[EnergyRewardInstance] = []
    show_requirement: Requirement | None = None
    upcoming_desc_key: str = ""
    upcoming_title_key: str = ""


class EnergyRewardInstance(_Leaf):
    """``EnergyRewardInstance`` in the Comlink schema."""

    amount: int = 0
    duration: int = 0
    start: int = 0
    type: int = 0  # enum EnergyRewardInstanceType


class EntryCategoryAllowed(_Leaf):
    """``EntryCategoryAllowed`` in the Comlink schema."""

    big_unit_limit: int = 0
    category_id: list[str] = []
    commander_category_id: list[str] = []
    era_exclusive: bool = False
    exclude_category_id: list[str] = []
    legend_limit: int = 0
    mandatory_datacron: MandatoryDatacron | None = None
    mandatory_roster_unit: list[MandatoryRosterUnit] = []
    match_type: int = 0  # enum CategoryMatchType
    maximum_allowed_unit_quantity: int = 0
    maximum_reinforcement: int = 0
    minimum_ability_level_all: int = 0
    minimum_ability_level_avg: int = 0
    minimum_era_level: int = 0
    minimum_galactic_power: int = 0
    minimum_mod_rarity: int = 0  # enum Rarity
    minimum_owned_unit_quantity: int = 0
    minimum_reinforcement: int = 0
    minimum_relic_tier: int = 0  # enum RelicTier
    minimum_required_unit_quantity: int = 0
    minimum_unit_level: int = 0
    minimum_unit_rarity: int = 0  # enum Rarity
    minimum_unit_tier: int = 0  # enum UnitTier
    unit_guide_minimum_required_unit_quantity: int = 0


class Environment(_Leaf):
    """``Environment`` in the Comlink schema."""

    layout: str = ""
    layout_prefab: str = ""
    prefab: str = ""


class EnvironmentCollection(_Leaf):
    """``EnvironmentCollection`` in the Comlink schema."""

    battle_environment: list[Environment] = []
    id: str = ""


class EpisodeDefinition(_Leaf):
    """``EpisodeDefinition`` in the Comlink schema."""

    character_quest_line: list[CharacterQuestLine] = []
    end_time: str = "0"  # int64
    episode_pass_icon: str = ""
    episode_pass_icon_free: str = ""
    episode_pass_icon_premium: str = ""
    episode_quest_block: list[QuestBlockDefinition] = []
    id: str = ""
    intro_quest_block: list[QuestBlockDefinition] = []
    objectives_view_background: str = ""
    premium_immediate_rank_reward_preview: list[RankRewardPreview] = []
    purchase_pass_popup_background: str = ""
    purchase_pass_popup_center_image_back: str = ""
    purchase_pass_popup_center_image_front: str = ""
    regular_immediate_rank_reward_preview: list[RankRewardPreview] = []
    repeatable_milestone: RepeatableMilestone | None = None
    start_time: str = "0"  # int64
    title: str = ""


class EquipmentDef(_Leaf):
    """``EquipmentDef`` in the Comlink schema."""

    action_link_lookup: list[LookupActionLink] = []
    equipment_stat: StatDef | None = None
    find_flow_disabled: bool = False
    icon_key: str = ""
    id: str = ""
    lookup_mission: list[LookupMission] = []
    mark: str = ""
    name_key: str = ""
    obtainable_time: str = "0"  # int64
    raid_immediate_lookup: list[LookupMission] = []
    raid_lookup: list[LookupMission] = []
    recipe_id: str = ""
    required_level: int = 0
    required_rarity: int = 0  # enum Rarity
    sell_value: CurrencyItem | None = None
    tier: int = 0  # enum UnitTier
    type: int = 0  # enum EquipmentType


class EquipmentSlot(_Leaf):
    """``EquipmentSlot`` in the Comlink schema."""

    equipment_id: str = ""
    slot: int = 0


class EraArenaDefinition(_Leaf):
    """``EraArenaDefinition`` in the Comlink schema."""

    daily_rank_reward_preview: list[RankRewardPreview] = []
    era_arena_home_environment: str = ""
    era_arena_panel_texture: str = ""
    era_battle_environment_collection_id: str = ""
    point_structure: EraArenaPointStructure | None = None
    weekly_rank_reward_preview: list[RankRewardPreview] = []


class EraArenaPlayerProfile(_Leaf):
    """``EraArenaPlayerProfile`` in the Comlink schema."""

    previous_day_rank: int = 0
    previous_day_squad: Squad | None = None


class EraArenaPointStructure(_Leaf):
    """``EraArenaPointStructure`` in the Comlink schema."""

    attempt: int = 0
    opponent_missing_health: BannerIncrement | None = None
    opponent_missing_protection: BannerIncrement | None = None
    player_remaining_health: BannerIncrement | None = None
    player_remaining_protection: BannerIncrement | None = None
    player_uninjured_unit: int = 0
    victory: int = 0
    win_hard: int = 0
    win_normal: int = 0


class EraDefinition(_Leaf):
    """``EraDefinition`` in the Comlink schema."""

    coliseum: ColiseumDefinition | None = None
    end_time_ms: str = "0"  # int64
    episode: list[str] = []
    era_arena: EraArenaDefinition | None = None
    era_frame_table: str = ""
    era_level: list[EraLevelDefinition] = []
    era_shard_count: int = 0
    era_start_journey_unit_texture: str = ""
    era_start_marquee_texture: str = ""
    era_start_marquee_texture_background: str = ""
    era_summary_texture: str = ""
    era_summary_texture_background: str = ""
    era_unit_id: list[str] = []
    expected_era_unit_count: int = 0
    icon: str = ""
    id: str = ""
    journey_unit: str = ""
    large_icon: str = ""
    loaned_unit: list[LoanedUnitEraDefinition] = []
    max_loaned_unit_era_level: int = 0
    missing_journey_unit: bool = False
    name_key: str = ""
    overcharge_config: OverchargeConfig | None = None
    shared_category: list[str] = []
    start_time_ms: str = "0"  # int64
    starting_loaned_unit_era_level: int = 0
    total_era_levels_reward_preview: list[RankRewardPreview] = []


class EraLevelDefinition(_Leaf):
    """``EraLevelDefinition`` in the Comlink schema."""

    current_ability_level: int = 0
    current_gear_pieces: int = 0
    current_gear_tier: int = 0  # enum UnitTier
    current_relic_tier: int = 0  # enum RelicTier
    current_unit_level: int = 0
    level: int = 0
    major_milestone: bool = False
    required_rarity: int = 0  # enum Rarity
    upgrade_recipe_id: str = ""


class EraUnitStatGroupStatus(_Leaf):
    """``EraUnitStatGroupStatus`` in the Comlink schema."""

    id: str = ""
    level: int = 0


class EraUnitStatus(_Leaf):
    """``EraUnitStatus`` in the Comlink schema."""

    applied_overcharge_points: int = 0
    era_level: int = 0
    stat_group_status: list[EraUnitStatGroupStatus] = []
    unit_base_id: str = ""


class EventBonus(_Leaf):
    """``EventBonus`` in the Comlink schema."""

    desc_key: str = ""
    icon_key: str = ""
    id: str = ""
    name_key: str = ""
    score_modifier: float = 0.0


class EventSampling(_Leaf):
    """``EventSampling`` in the Comlink schema."""

    event_id: str = ""
    non_spender_value: int = 0
    spender_value: int = 0


class Events(_Leaf):
    """The ``/getEvents`` response."""

    game_event: list[GameEvent] = []


class Feat(_Leaf):
    """``Feat`` in the Comlink schema."""

    challenge_id: str = ""


class ForcedPlayerSquad(_Leaf):
    """``ForcedPlayerSquad`` in the Comlink schema."""

    squad: Squad | None = None
    squad_unit: list[Unit] = []


class GalacticBundle(_Leaf):
    """``GalacticBundle`` in the Comlink schema."""

    id: str = ""
    info: str = ""
    inventory_item: list[BucketItem] = []
    primary_galactic_bundle: bool = False
    tabs: list[GalacticBundleTab] = []
    target_player_level: int = 0
    unit_upgrade: list[UnitUpgrade] = []


class GalacticBundleMainElement(_Leaf):
    """``GalacticBundleMainElement`` in the Comlink schema."""

    description: str = ""
    element_type: int = 0  # enum GalacticBundleMainElementType
    image: str = ""
    inventory_type: int = 0  # enum GalacticBundleMainElementInventoryType
    page: list[GalacticBundleMainElementPage] = []
    title: str = ""


class GalacticBundleMainElementPage(_Leaf):
    """``GalacticBundleMainElementPage`` in the Comlink schema."""

    description: list[str] = []
    image: str = ""
    sprite: list[str] = []
    title: str = ""


class GalacticBundleTab(_Leaf):
    """``GalacticBundleTab`` in the Comlink schema."""

    image: str = ""
    main_element: GalacticBundleMainElement | None = None
    text: str = ""


class GameData(_Leaf):
    """The ``/data`` response."""

    ability: list[Ability] = []
    ability_decision_tree: list[AbilityDecisionTree] = []
    artifact_definition: list[ArtifactDefinition] = []
    artifact_tier_definition: list[ArtifactTierDefinition] = []
    battle_environments: list[BattleEnvironment] = []
    battle_targeting_rule: list[EffectTarget] = []
    calendar_category_definition: list[CalendarCategoryDefinition] = []
    campaign: list[Campaign] = []
    category: list[Category] = []
    challenge: list[Challenge] = []
    challenge_style: list[ChallengeStyle] = []
    conquest_definition: list[ConquestDefinition] = []
    conquest_mission: list[ConquestMission] = []
    consumable_definition: list[ConsumableDefinition] = []
    consumable_tier_definition: list[ConsumableTierDefinition] = []
    consumable_type: list[ConsumableType] = []
    cooldown: list[Cooldown] = []
    daily_action_cap: list[DailyActionCap] = []
    daily_login_reward_definition: list[DailyLoginRewardDefinition] = []
    datacron_affix_template_set: list[DatacronAffixTemplateSet] = []
    datacron_help_entry: list[DatacronHelpEntry] = []
    datacron_set: list[DatacronSet] = []
    datacron_template: list[DatacronTemplate] = []
    displayable_enemy: list[UnitDefPreview] = []
    effect: list[Effect] = []
    effect_icon_priority: list[str] = []
    energy_reward: list[EnergyRewardDefinition] = []
    environment_collection: list[EnvironmentCollection] = []
    episode_definition: list[EpisodeDefinition] = []
    equipment: list[EquipmentDef] = []
    era_definition: list[EraDefinition] = []
    event_bonus: list[EventBonus] = []
    event_sampling: list[EventSampling] = []
    galactic_bundle: list[GalacticBundle] = []
    guild_banner: GuildBannerDef | None = None
    guild_exchange_item: list[GuildExchangeItem] = []
    guild_raid: list[GuildRaid] = []
    guild_raid_global_config: GuildRaidGlobalConfig | None = None
    help_entry: list[HelpEntry] = []
    lightspeed_token: list[LightspeedTokenDefinition] = []
    linked_store_item: list[LinkedStoreItem] = []
    linking_reward: BucketItem | None = None
    material: list[CraftingMaterialDef] = []
    mod_recommendation: list[ModRecommendation] = []
    mystery_box: list[MysteryBoxDefinition] = []
    mystery_stat_mod: list[MysteryStatModDefinition] = []
    overcharge_definition: list[OverchargeDefinition] = []
    overcharge_point_mission_lookup: OverchargePointMissionLookupItem | None = None
    overcharge_stat_group: list[OverchargeStatGroup] = []
    persistent_vfx: list[PersistentVfx] = []
    player_portrait: list[PlayerPortraitDefinition] = []
    player_title: list[PlayerTitleDefinition] = []
    power_up_bundle: list[PowerUpBundle] = []
    raid_config: list[GuildRaidConfig] = []
    recipe: list[Recipe] = []
    recommended_squad: list[RecommendedSquad] = []
    relic_tier_definition: list[RelicTierDefinition] = []
    requirement: list[Requirement] = []
    saved_squad_config: list[SaveSquadConfig] = []
    scavenger_conversion_set: list[ConversionSet] = []
    season_definition: list[SeasonDefinition] = []
    season_division_definition: list[SeasonDivisionDefinition] = []
    season_league_definition: list[SeasonLeagueDefinition] = []
    season_reward_table: list[SeasonRewardTable] = []
    skill: list[SkillDefinition] = []
    social_status: SocialStatus | None = None
    starter_guild: list[StarterGuildDef] = []
    stat_mod: list[StatModDefinition] = []
    stat_mod_set: list[StatModSetDefinition] = []
    stat_progression: list[StatProgression] = []
    table: list[Table] = []
    targeting_set: list[TargetingSet] = []
    territory_battle_definition: list[TerritoryBattleDefinition] = []
    territory_tournament_daily_reward_table: TerritoryTournamentDailyRewardTable | None = None
    territory_tournament_definition: list[TerritoryTournamentDefinition] = []
    territory_tournament_division_definition: list[TerritoryTournamentDivisionDefinition] = []
    territory_tournament_league_definition: list[TerritoryTournamentLeagueDefinition] = []
    territory_war_definition: list[TerritoryWarDefinition] = []
    time_zone_change_config: TimeZoneChangeConfig | None = None
    unit_guide_definition: list[UnitGuideDefinition] = []
    unit_guide_layout: list[UnitGuideLayout] = []
    units: list[UnitDef] = []
    unlock_announcement_definition: list[UnlockAnnouncementDefinition] = []
    war_definition: list[WarDef] = []
    xp_table: list[XpTable] = []


class GameEvent(_Leaf):
    """``GameEvent`` in the Comlink schema."""

    campaign_element_identifier: CampaignElementIdentifier | None = None
    combat_type: int = 0  # enum CombatType
    conquest_id: str = ""
    defensive_squad_type: int = 0  # enum SquadType
    defensive_squad_usage_cost_enabled: bool = False
    desc_key: str = ""
    desc_key_unit_criteria_met: str = ""
    details_type: int = 0  # enum GameEventDetailsType
    encounter_message: list[ContextualMessageGroup] = []
    environment: list[Environment] = []
    faction_image: str = ""
    feat: list[Feat] = []
    hide_completed: bool = False
    icon: str = ""
    icon_attack: str = ""
    icon_join: str = ""
    icon_set_defense: str = ""
    id: str = ""
    image: str = ""
    image_effect: str = ""
    instance: list[GameEventInstance] = []
    linked_store_item_id: list[str] = []
    marquee_unit_base_id: str = ""
    marquee_unit_texture: str = ""
    name_key: str = ""
    preview_key: str = ""
    priority: int = 0
    push_notification_desc_key: str = ""
    push_notification_title_key: str = ""
    rank_reward_preview: list[RankRewardPreview] = []
    review_key: str = ""
    season_def_id: str = ""
    show_future_events_in_find_flow: bool = False
    squad_type: int = 0  # enum SquadType
    status: int = 0  # enum GameEventStatus
    summary_key: str = ""
    territory_map_id: str = ""
    type: int = 0  # enum GameEventType
    ui_location: int = 0  # enum GameEventUILocation
    unlock_requirement_id: str = ""
    unlock_requirement_localization_key: str = ""


class GameEventInstance(_Leaf):
    """``GameEventInstance`` in the Comlink schema."""

    campaign_element_identifier: CampaignElementIdentifier | None = None
    defensive_squad_save_time_limit: str = "0"  # int64
    defensive_squad_size: int = 0
    display_end_time: str = "0"  # int64
    display_start_time: str = "0"  # int64
    end_time: str = "0"  # int64
    entry_category_allowed: EntryCategoryAllowed | None = None
    id: str = ""
    joined: bool = False
    linked_event_id: list[str] = []
    rank_reward_preview: list[RankRewardPreview] = []
    reward_preview: list[BucketItem] = []
    reward_time: str = "0"  # int64
    roster_refresh_time: str = "0"  # int64
    start_time: str = "0"  # int64
    summary_key: str = ""
    supports_push_notifications: bool = False
    system_modifier: SystemModifier | None = None
    time_limited: bool = False
    unit_daily_usage_cap_key: str = ""


class GameMetadata(_Leaf):
    """The ``/metadata`` response."""

    asset_path: str = ""
    asset_subpath: str = ""
    asset_version: int = 0
    client_cache: list[ClientCacheEntry] = []
    config: list[ConfigEntry] = []
    debug_mode: bool = False
    eadp_parameters: EADPParameters | None = None
    gamedata_revision: str = ""
    latest_gamedata_version: str = ""
    latest_localization_bundle_version: str = ""
    latest_localization_revision: str = ""
    latest_segmented_content_version: str = ""
    mono_extra_memory_allocation_divisor: int = 0
    quality_data: ClientQualityData | None = None
    resource_cache_memory_limit: int = 0
    server_property: list[ServerProperty] = []
    server_timestamp: str = "0"  # int64
    server_version: str = ""
    tex_format: str = ""


class GraduatingTerritoryReward(_Leaf):
    """``GraduatingTerritoryReward`` in the Comlink schema."""

    defend_number: int = 0
    reward: TerritoryReward | None = None


class Guild(_Leaf):
    """``Guild`` in the Comlink schema."""

    guild_events: list[GameEvent] = []
    inventory: GuildInventory | None = None
    invite_status: list[GuildInviteStatus] = []
    last_raid_points_summary: list[GuildRaidPointsSummary] = []
    member: list[GuildMember] = []
    next_challenges_refresh: str = "0"  # int64
    profile: GuildProfile | None = None
    progress: GuildProgress | None = None
    raid_result: list[GuildRaidResult] = []
    raid_status: list[GuildRaidStatus] = []
    recent_raid_result: list[GuildRaidResult] = []
    recent_territory_battle_result: list[TerritoryBattleResult] = []
    recent_territory_war_result: list[TerritoryWarResult] = []
    room_available: list[RoomData] = []
    stat: list[GuildStat] = []
    territory_battle_result: list[TerritoryBattleResult] = []
    territory_battle_status: list[TerritoryBattleStatus] = []
    territory_war_status: list[TerritoryWarStatus] = []


class GuildBannerColorDef(_Leaf):
    """``GuildBannerColorDef`` in the Comlink schema."""

    background_color: str = ""
    hidden: bool = False
    id: str = ""
    tint_color: str = ""


class GuildBannerDef(_Leaf):
    """``GuildBannerDef`` in the Comlink schema."""

    color: list[GuildBannerColorDef] = []
    logo: list[str] = []
    logo_definition: list[GuildBannerLogoDef] = []


class GuildBannerLogoDef(_Leaf):
    """``GuildBannerLogoDef`` in the Comlink schema."""

    hidden: bool = False
    id: str = ""
    logo: str = ""
    ui_logo: str = ""


class GuildEventTracker(_Leaf):
    """``GuildEventTracker`` in the Comlink schema."""

    completed_stars: str = "0"  # int64
    definition_id: str = ""
    end_time: str = "0"  # int64


class GuildExchangeItem(_Leaf):
    """``GuildExchangeItem`` in the Comlink schema."""

    item: BucketItem | None = None


class GuildInventory(_Leaf):
    """``GuildInventory`` in the Comlink schema."""

    currency_item: list[CurrencyItem] = []
    current_daily_limit: list[CurrencyItem] = []


class GuildInviteStatus(_Leaf):
    """``GuildInviteStatus`` in the Comlink schema."""

    expire_time: str = "0"  # int64
    guild_id: str = ""
    last_active_time: str = "0"  # int64
    leader_unit: Unit | None = None
    player_id: str = ""
    player_level: int = 0
    player_name: str = ""
    player_portrait_id: str = ""
    sent_time: str = "0"  # int64
    territory_tournament_league_id: str = ""
    type: int = 0  # enum GuildInviteType


class GuildLeaderboard(_Leaf):
    """``GuildLeaderboard`` in the Comlink schema."""

    guild: list[GuildProfile] = []
    leaderboard_id: GuildLeaderboardId | None = None
    reset_timestamp: str = "0"  # int64


class GuildLeaderboardId(_Leaf):
    """``GuildLeaderboardId`` in the Comlink schema."""

    def_id: str = ""
    leaderboard_type: int = 0  # enum GuildLeaderboardType
    month_offset: int = 0


class GuildLeaderboardResponse(_Leaf):
    """The ``/getGuildLeaderboard`` response."""

    leaderboard: list[GuildLeaderboard] = []


class GuildMember(_Leaf):
    """``GuildMember`` in the Comlink schema."""

    character_galactic_power: str = "0"  # int64
    galactic_power: str = "0"  # int64
    guild_join_time: str = "0"  # int64
    guild_xp: int = 0
    last_activity_time: str = "0"  # int64
    league_id: str = ""
    lifetime_season_score: str = "0"  # int64
    member_contribution: list[GuildMemberContribution] = []
    member_level: int = 0  # enum GuildMemberLevel
    nucleus_id: str = ""
    player_id: str = ""
    player_level: int = 0
    player_name: str = ""
    player_portrait: str = ""
    player_title: str = ""
    season_status: list[SeasonStatus] = []
    ship_galactic_power: str = "0"  # int64


class GuildMemberContribution(_Leaf):
    """``GuildMemberContribution`` in the Comlink schema."""

    current_value: str = "0"  # int64
    lifetime_value: str = "0"  # int64
    type: int = 0  # enum MemberContributionType


class GuildProfile(_Leaf):
    """``GuildProfile`` in the Comlink schema."""

    auto_launch_config: GuildRaidLaunchConfig | None = None
    banner_color_id: str = ""
    banner_logo_id: str = ""
    chat_channel_id: str = ""
    enrollment_status: int = 0  # enum EnrollmentStatus
    external_message_key: str = ""
    guild_event_tracker: list[GuildEventTracker] = []
    guild_galactic_power: str = "0"  # int64
    guild_galactic_power_for_requirement: str = "0"  # int64
    guild_type: str = ""
    id: str = ""
    leaderboard_score: str = "0"  # int64
    level: int = 0
    level_requirement: int = 0
    logo_background: str = ""
    member_count: int = 0
    member_max: int = 0
    message_criteria_key: list[str] = []
    name: str = ""
    raid_launch_config: list[GuildRaidLaunchConfig] = []
    raid_win: int = 0
    rank: int = 0
    single_launch_config: GuildRaidLaunchConfig | None = None
    trophy: int = 0


class GuildProgress(_Leaf):
    """``GuildProgress`` in the Comlink schema."""

    raid_progress: list[GuildRaidProgress] = []


class GuildRaid(_Leaf):
    """``GuildRaid`` in the Comlink schema."""

    audio_defeat_key: str = ""
    audio_victory_key: str = ""
    campaign_element_identifier: CampaignElementIdentifier | None = None
    currency_reward: list[str] = []
    desc_key: str = ""
    guild_rewards_require_attempt: bool = False
    icon_prefab: str = ""
    id: str = ""
    image: str = ""
    info_image: str = ""
    legacy_raid: bool = False
    lockout: GuildRaidLockout | None = None
    name_key: str = ""
    portrait_icon: str = ""
    priority: int = 0
    promotion_key: str = ""
    raid_sim: GuildRaidSim | None = None
    squad_type: int = 0  # enum SquadType
    summary_key: str = ""


class GuildRaidConfig(_Leaf):
    """``GuildRaidConfig`` in the Comlink schema."""

    id: str = ""
    raid_duration: str = "0"  # int64
    raid_type: int = 0  # enum GuildRaidType
    roster_refresh: GuildRaidRosterRefresh | None = None
    roster_refresh_type: int = 0  # enum GuildRaidRosterRefreshType


class GuildRaidGlobalConfig(_Leaf):
    """``GuildRaidGlobalConfig`` in the Comlink schema."""

    guild_raid_lockout: GuildRaidLockout | None = None
    late_entry_participation_lockout_seconds: str = "0"  # int64


class GuildRaidLaunchConfig(_Leaf):
    """``GuildRaidLaunchConfig`` in the Comlink schema."""

    auto_launch: bool = False
    auto_launch_immediately: bool = False
    auto_launch_time: str = "0"  # int64
    auto_sim_enabled: bool = False
    campaign_mission_identifier: CampaignElementIdentifier | None = None
    immediate: bool = False
    join_period_duration: str = "0"  # int64
    raid_id: str = ""
    scheduled_utc_offset_seconds: str = "0"  # int64


class GuildRaidLockout(_Leaf):
    """``GuildRaidLockout`` in the Comlink schema."""

    lockout_end_time: str = "0"  # int64
    lockout_start_time: str = "0"  # int64


class GuildRaidPointsSummary(_Leaf):
    """``GuildRaidPointsSummary`` in the Comlink schema."""

    identifier: CampaignElementIdentifier | None = None
    total_points: str = "0"  # int64


class GuildRaidProgress(_Leaf):
    """``GuildRaidProgress`` in the Comlink schema."""

    identifier: CampaignElementIdentifier | None = None
    progress: int = 0  # enum CampaignElementProgress
    win_count: int = 0


class GuildRaidResult(_Leaf):
    """``GuildRaidResult`` in the Comlink schema."""

    cached_rewards: CachedRaidRewards | None = None
    duration: str = "0"  # int64
    encounter_progress: list[str] = []  # int64
    end_time: str = "0"  # int64
    guild_reward_score: str = "0"  # int64
    identifier: CampaignElementIdentifier | None = None
    outcome: int = 0  # enum RaidOutcome
    participation_lockout_time: str = "0"  # int64
    progress: float = 0.0
    raid_id: str = ""
    raid_member: list[RaidMember] = []


class GuildRaidRosterRefresh(_Leaf):
    """``GuildRaidRosterRefresh`` in the Comlink schema."""

    type: str = ""
    value: list[int] = []


class GuildRaidSim(_Leaf):
    """``GuildRaidSim`` in the Comlink schema."""

    campaign_element_identifier: CampaignElementIdentifier | None = None
    requirement_id: str = ""
    sim_reward: list[BucketItem] = []


class GuildRaidStatus(_Leaf):
    """``GuildRaidStatus`` in the Comlink schema."""

    activate_time_ms: str = "0"  # int64
    cached_rewards: CachedRaidRewards | None = None
    claimed_immediate_rewards: list[int] = []
    current_encounter_points_scored: int = 0
    eligible_for_rewards: bool = False
    encounter_id: str = ""
    exhausted_datacron_id: list[str] = []
    expire_time: str = "0"  # int64
    forbid_late_entry: bool = False
    guild_reward_score: str = "0"  # int64
    has_player_participated: bool = False
    identifier: CampaignElementIdentifier | None = None
    ineligible_member_id: list[str] = []
    instance_id: str = ""
    join_period_end_time_ms: str = "0"  # int64
    last_encounter_id_player_participated: str = ""
    opponent_unit_state: list[BattleUnitState] = []
    player_unit_state: list[BattleUnitState] = []
    raid_id: str = ""
    raid_member: list[RaidMember] = []
    raid_state: int = 0  # enum RaidState
    roster_refresh_time: str = "0"  # int64
    tally_end_time: str = "0"  # int64


class GuildSearchResults(_Leaf):
    """The ``/getGuilds`` response."""

    guild: list[GuildProfile] = []
    include_starter_guild: bool = False
    total_records: int = 0


class GuildStat(_Leaf):
    """``GuildStat`` in the Comlink schema."""

    id: str = ""
    value: str = "0"  # int64


class HelpEntry(_Leaf):
    """``HelpEntry`` in the Comlink schema."""

    id: int = 0  # enum HelpType
    tile: list[HelpTile] = []


class HelpTile(_Leaf):
    """``HelpTile`` in the Comlink schema."""

    image: str = ""
    text_key: str = ""
    title_key: str = ""


class LeaderboardData(_Leaf):
    """``LeaderboardData`` in the Comlink schema."""

    id: str = ""
    player: list[LeaderboardPlayer] = []
    player_status: LeaderboardStatus | None = None


class LeaderboardGuild(_Leaf):
    """``LeaderboardGuild`` in the Comlink schema."""

    banner_color_id: str = ""
    banner_logo_id: str = ""
    guild_type_id: str = ""
    id: str = ""
    name: str = ""


class LeaderboardPlayer(_Leaf):
    """``LeaderboardPlayer`` in the Comlink schema."""

    guild: LeaderboardGuild | None = None
    id: str = ""
    is_fake: bool = False
    level: int = 0
    name: str = ""
    player_rating: PlayerRating | None = None
    portrait: str = ""
    power: int = 0
    pvp_status: LeaderboardStatus | None = None
    season_league_id: str = ""
    seasons_lifetime_score: str = "0"  # int64
    squad_unit: list[Unit] = []
    tier: int = 0
    title: str = ""


class LeaderboardResponse(_Leaf):
    """The ``/getLeaderboard`` response."""

    leaderboard: list[LeaderboardData] = []
    player: list[LeaderboardPlayer] = []
    player_status: LeaderboardStatus | None = None


class LeaderboardStatus(_Leaf):
    """``LeaderboardStatus`` in the Comlink schema."""

    rank: int = 0
    rank_delta: int = 0
    score: int = 0
    score_delta: int = 0
    tier: int = 0


class LeagueDivisionRewardPreview(_Leaf):
    """``LeagueDivisionRewardPreview`` in the Comlink schema."""

    detailed_reward: list[BucketItem] = []
    division: int = 0
    primary_reward: list[BucketItem] = []


class LightspeedTokenDefinition(_Leaf):
    """``LightspeedTokenDefinition`` in the Comlink schema."""

    action_link_lookup: list[LookupActionLink] = []
    applicable_unit_defs: list[str] = []
    combat_type: int = 0  # enum CombatType
    description_key: str = ""
    dismantling_reward: list[BucketItem] = []
    exclude_tag: list[str] = []
    id: str = ""
    include_tag: list[str] = []
    lookup_mission: list[LookupMission] = []
    name_key: str = ""
    raid_immediate_lookup: list[LookupMission] = []
    raid_lookup: list[LookupMission] = []
    release_era_tag: str = ""
    token_image: str = ""
    token_tier_large_sprite: str = ""
    token_tier_small_sprite: str = ""
    unit_upgrade: UnitUpgrade | None = None


class LinkedStoreItem(_Leaf):
    """``LinkedStoreItem`` in the Comlink schema."""

    contextual_store_item: list[ContextualStoreItem] = []
    link_id: str = ""
    store_item: list[str] = []
    type: int = 0  # enum LinkedStoreItemType


class LoanedEraUnitStatus(_Leaf):
    """``LoanedEraUnitStatus`` in the Comlink schema."""

    applied_overcharge_points: int = 0
    stat_group_status: list[EraUnitStatGroupStatus] = []
    unit_base_id: str = ""


class LoanedUnitEraDefinition(_Leaf):
    """``LoanedUnitEraDefinition`` in the Comlink schema."""

    expire_time: str = "0"  # int64
    id: str = ""


class LookupActionLink(_Leaf):
    """``LookupActionLink`` in the Comlink schema."""

    action_link: ActionLink | None = None
    desk_key: str = ""


class LookupMission(_Leaf):
    """``LookupMission`` in the Comlink schema."""

    mission_identifier: CampaignElementIdentifier | None = None
    requirement_id: list[str] = []


class MandatoryDatacron(_Leaf):
    """``MandatoryDatacron`` in the Comlink schema."""

    min_level: int = 0
    set_id: int = 0
    template_id: str = ""


class MandatoryRosterUnit(_Leaf):
    """``MandatoryRosterUnit`` in the Comlink schema."""

    id: str = ""
    slot: int = 0


class MessageContextData(_Leaf):
    """``MessageContextData`` in the Comlink schema."""

    reward_preview: list[BucketItem] = []


class MessageDialog(_Leaf):
    """``MessageDialog`` in the Comlink schema."""

    desc_key: str = ""
    title_key: str = ""


class MissionGrantedAbility(_Leaf):
    """``MissionGrantedAbility`` in the Comlink schema."""

    ability_id: str = ""
    condition_desc_key: str = ""
    modifier_data: AbilityModifierData | None = None
    overlay_sprite_name: str = ""
    rank_label_override_key: str = ""
    show_in_platoon_view: bool = False
    target_rule_id: str = ""
    unlock_requirement: Requirement | None = None
    use_overlay_icon: bool = False
    zones_to_apply_to: list[str] = []


class ModRecommendation(_Leaf):
    """``ModRecommendation`` in the Comlink schema."""

    id: str = ""
    primary_stat_recommendation: list[ModRecommendationPrimaryStat] = []
    secondary_stat_recommendation: list[int] = []  # enum UnitStat
    set_recommendation: list[ModRecommendationSetBonus] = []
    tip_key: str = ""


class ModRecommendationPrimaryStat(_Leaf):
    """``ModRecommendationPrimaryStat`` in the Comlink schema."""

    slot: int = 0  # enum StatModSlot
    stat: list[int] = []  # enum UnitStat


class ModRecommendationSetBonus(_Leaf):
    """``ModRecommendationSetBonus`` in the Comlink schema."""

    mod_set_id: str = ""
    quantity: int = 0


class ModifierItem(_Leaf):
    """``ModifierItem`` in the Comlink schema."""

    category: str = ""
    id: str = ""
    material_type: int = 0  # enum MaterialType
    type: int = 0  # enum ItemType


class ModifierLocation(_Leaf):
    """``ModifierLocation`` in the Comlink schema."""

    identifier: str = ""
    type: int = 0  # enum ModifierLocationType


class MysteryBoxDefinition(_Leaf):
    """``MysteryBoxDefinition`` in the Comlink schema."""

    desc_key: str = ""
    details_desc_key: str = ""
    details_title_key: str = ""
    icon_text_key: str = ""
    id: str = ""
    preview_item: list[BucketItem] = []
    show_primary_rewards: bool = False
    texture: str = ""
    title_key: str = ""


class MysteryStatModDefinition(_Leaf):
    """``MysteryStatModDefinition`` in the Comlink schema."""

    desc_key: str = ""
    id: str = ""
    max_rarity: int = 0  # enum Rarity
    max_tier: int = 0  # enum StatModTier
    min_rarity: int = 0  # enum Rarity
    min_tier: int = 0  # enum StatModTier
    set_id: str = ""
    slot: list[int] = []  # enum StatModSlot
    slot_old: int = 0  # enum StatModSlot


class OverchargeConfig(_Leaf):
    """``OverchargeConfig`` in the Comlink schema."""

    max_points: int = 0
    overcharge_id: str = ""
    recommendation: list[OverchargeRecommendation] = []


class OverchargeDefinition(_Leaf):
    """``OverchargeDefinition`` in the Comlink schema."""

    id: str = ""
    levels_per_tier_table_id: str = ""
    stat_group_id: list[str] = []


class OverchargePointMissionLookupItem(_Leaf):
    """``OverchargePointMissionLookupItem`` in the Comlink schema."""

    action_link_lookup: list[LookupActionLink] = []
    mission_lookup: list[LookupMission] = []
    raid_immediate_lookup: list[LookupMission] = []
    raid_lookup: list[LookupMission] = []


class OverchargeRecommendation(_Leaf):
    """``OverchargeRecommendation`` in the Comlink schema."""

    stat_group_id: list[str] = []
    unit_id: str = ""


class OverchargeStatGroup(_Leaf):
    """``OverchargeStatGroup`` in the Comlink schema."""

    icon: str = ""
    id: str = ""
    name_key: str = ""
    tier: list[OverchargeStatGroupTier] = []


class OverchargeStatGroupTier(_Leaf):
    """``OverchargeStatGroupTier`` in the Comlink schema."""

    level_cost: int = 0
    stat_progression: StatProgression | None = None


class PersistentVfx(_Leaf):
    """``PersistentVfx`` in the Comlink schema."""

    id: str = ""
    line_override: str = ""
    prefab: str = ""
    priority: int = 0


class PersistentVfxReference(_Leaf):
    """``PersistentVfxReference`` in the Comlink schema."""

    id: str = ""


class PlayerArenaProfile(_Leaf):
    """The ``/playerArena`` response."""

    ally_code: str = "0"  # int64
    level: int = 0
    lifetime_season_score: str = "0"  # int64
    local_time_zone_offset_minutes: int = 0
    name: str = ""
    nucleus_id: str = ""
    player_id: str = ""
    player_rating: PlayerRating | None = None
    pvp_profile: list[PlayerPvpProfile] = []


class PlayerPortrait(_Leaf):
    """``PlayerPortrait`` in the Comlink schema."""

    id: str = ""


class PlayerPortraitDefinition(_Leaf):
    """``PlayerPortraitDefinition`` in the Comlink schema."""

    desc_key: str = ""
    hidden: bool = False
    icon: str = ""
    id: str = ""
    name_key: str = ""
    obtainable: bool = False


class PlayerProfile(_Leaf):
    """The ``/player`` response."""

    ally_code: str = "0"  # int64
    datacron: list[Datacron] = []
    era_arena_profile: EraArenaPlayerProfile | None = None
    era_status_id: str = ""
    era_unit_status: list[EraUnitStatus] = []
    guild_banner_color: str = ""
    guild_banner_logo: str = ""
    guild_id: str = ""
    guild_logo_background: str = ""
    guild_name: str = ""
    guild_type_id: str = ""
    last_activity_time: str = "0"  # int64
    level: int = 0
    lifetime_season_score: str = "0"  # int64
    loaned_era_unit_status: list[LoanedEraUnitStatus] = []
    loaned_unit_era_level: int = 0
    local_time_zone_offset_minutes: int = 0
    name: str = ""
    nucleus_id: str = ""
    overcharge_points: int = 0
    player_id: str = ""
    player_rating: PlayerRating | None = None
    profile_stat: list[PlayerProfileStat] = []
    pvp_profile: list[PlayerPvpProfile] = []
    roster_unit: list[Unit] = []
    season_status: list[SeasonStatus] = []
    selected_player_portrait: PlayerPortrait | None = None
    selected_player_title: PlayerTitle | None = None
    unlocked_player_portrait: list[PlayerPortrait] = []
    unlocked_player_title: list[PlayerTitle] = []


class PlayerProfileStat(_Leaf):
    """``PlayerProfileStat`` in the Comlink schema."""

    index: int = 0
    name_key: str = ""
    value: str = "0"  # int64
    version_key: str = ""


class PlayerPvpProfile(_Leaf):
    """``PlayerPvpProfile`` in the Comlink schema."""

    event_id: str = ""
    rank: int = 0
    squad: Squad | None = None
    tab: int = 0  # enum PlayerProfileTab


class PlayerRankStatus(_Leaf):
    """``PlayerRankStatus`` in the Comlink schema."""

    division_id: int = 0
    league_id: str = ""


class PlayerRating(_Leaf):
    """``PlayerRating`` in the Comlink schema."""

    player_rank_status: PlayerRankStatus | None = None
    player_skill_rating: PlayerSkillRating | None = None


class PlayerSkillRating(_Leaf):
    """``PlayerSkillRating`` in the Comlink schema."""

    skill_rating: int = 0


class PlayerTitle(_Leaf):
    """``PlayerTitle`` in the Comlink schema."""

    id: str = ""


class PlayerTitleDefinition(_Leaf):
    """``PlayerTitleDefinition`` in the Comlink schema."""

    desc_key: str = ""
    hidden: bool = False
    id: str = ""
    name_key: str = ""
    obtainable: bool = False
    short_desc_key: str = ""


class PointAtElement(_Leaf):
    """``PointAtElement`` in the Comlink schema."""

    bartender_texture: str = ""
    clamp: bool = False
    delay_seconds: float = 0.0
    element_id: str = ""
    image_height: int = 0
    image_offset_x: int = 0
    image_offset_y: int = 0
    image_source: str = ""
    image_width: int = 0
    offset_x: int = 0
    offset_y: int = 0
    pointer_type: int = 0  # enum PointerType
    rotation: float = 0.0
    rotation_behavior: int = 0  # enum PointAtRotationBehavior
    scrim_blocking: bool = False
    scrim_visible: bool = False
    show_arrow: bool = False
    show_bartender: bool = False
    show_highlight: bool = False
    show_text: bool = False
    tap_dismiss: bool = False
    text_offset_anchor: str = ""
    text_offset_x: int = 0
    text_offset_y: int = 0
    update: bool = False


class Position(_Leaf):
    """``Position`` in the Comlink schema."""

    x: str = ""
    y: str = ""
    z: str = ""


class PowerUpBundle(_Leaf):
    """``PowerUpBundle`` in the Comlink schema."""

    auto_select_tier: bool = False
    id: str = ""
    target_gear_tier: int = 0  # enum UnitTier
    target_level: int = 0


class QuestBlockDefinition(_Leaf):
    """``QuestBlockDefinition`` in the Comlink schema."""

    headline_quest_complete_requirement: int = 0
    headline_reward: BucketItem | None = None
    id: str = ""
    quest_preview: list[QuestPreview] = []
    title: str = ""


class QuestPreview(_Leaf):
    """``QuestPreview`` in the Comlink schema."""

    challenge_id: str = ""
    unlock_time: str = "0"  # int64


class RaidAbilityOverride(_Leaf):
    """``RaidAbilityOverride`` in the Comlink schema."""

    ability_id: str = ""
    icon: str = ""
    loc_key: str = ""
    target_rule_id: str = ""


class RaidBlackboardPointSource(_Leaf):
    """``RaidBlackboardPointSource`` in the Comlink schema."""

    id: str = ""
    loc_key: str = ""


class RaidMember(_Leaf):
    """``RaidMember`` in the Comlink schema."""

    member_attempt: int = 0
    member_progress: str = "0"  # int64
    member_rank: int = 0
    player_id: str = ""


class RaidModifier(_Leaf):
    """``RaidModifier`` in the Comlink schema."""

    ability_override: list[RaidAbilityOverride] = []
    desc_key: str = ""
    granted_ability: list[MissionGrantedAbility] = []
    override_relic_tier: int = 0  # enum RelicTier
    required_relic_tier: int = 0  # enum RelicTier
    required_unit_tier: int = 0  # enum UnitTier
    score_multiplier_unscaled: str = "0"  # int64


class RaidPointsStructure(_Leaf):
    """``RaidPointsStructure`` in the Comlink schema."""

    blackboard_point_source: list[RaidBlackboardPointSource] = []
    modifier: list[RaidModifier] = []


class RankRewardPreview(_Leaf):
    """``RankRewardPreview`` in the Comlink schema."""

    detailed_reward: list[BucketItem] = []
    primary_reward: list[BucketItem] = []
    rank_end: int = 0
    rank_start: int = 0


class Recipe(_Leaf):
    """``Recipe`` in the Comlink schema."""

    craft_requirement: Requirement | None = None
    desc_key: str = ""
    id: str = ""
    ingredients: list[BucketItem] = []
    required_era_level: int = 0
    result: BucketItem | None = None
    type: int = 0  # enum RecipeType
    unlock_level: int = 0
    view_requirement: Requirement | None = None


class RecommendedSquad(_Leaf):
    """``RecommendedSquad`` in the Comlink schema."""

    action_link: ActionLink | None = None
    description_key: str = ""
    hide_requirement: Requirement | None = None
    id: str = ""
    name: str = ""
    show_requirement: Requirement | None = None
    thumbnail: str = ""
    unit_def_id: list[str] = []


class Relic(_Leaf):
    """``Relic`` in the Comlink schema."""

    current_tier: int = 0  # enum RelicTier


class RelicDefinition(_Leaf):
    """``RelicDefinition`` in the Comlink schema."""

    alignment_color_override: str = ""
    name_key: str = ""
    relic_tier_definition_id: list[str] = []
    texture: str = ""
    upgrade_table_id: str = ""


class RelicTierDefinition(_Leaf):
    """``RelicTierDefinition`` in the Comlink schema."""

    id: str = ""
    relic_stat_table: str = ""
    stat: StatDef | None = None
    tier: int = 0  # enum RelicTier


class RepeatableMilestone(_Leaf):
    """``RepeatableMilestone`` in the Comlink schema."""

    point_interval: int = 0
    reward: BucketItem | None = None


class Requirement(_Leaf):
    """``Requirement`` in the Comlink schema."""

    desc_key: str = ""
    eval_type: int = 0  # enum EvaluationType
    id: str = ""
    requirement_item: list[RequirementItem] = []


class RequirementItem(_Leaf):
    """``RequirementItem`` in the Comlink schema."""

    date_param: str = "0"  # int64
    id: str = ""
    loc_key: str = ""
    negate: bool = False
    roster_unit_type: int = 0  # enum RosterUnitType
    type: int = 0  # enum RequirementType
    value: int = 0


class RoomData(_Leaf):
    """``RoomData`` in the Comlink schema."""

    creation_time: str = "0"  # int64
    name: str = ""
    owner_id: str = ""
    room_id: str = ""
    topic: str = ""
    type: int = 0  # enum RoomType


class SaveSquadConfig(_Leaf):
    """``SaveSquadConfig`` in the Comlink schema."""

    desc_key: str = ""
    id: str = ""
    tournament_map_definition_id: str = ""


class ScaleItemModifier(_Leaf):
    """``ScaleItemModifier`` in the Comlink schema."""

    scale: int = 0
    target: list[ModifierItem] = []


class SeasonDefinition(_Leaf):
    """``SeasonDefinition`` in the Comlink schema."""

    division_skill_boundary: list[SeasonDivisionSkillBoundary] = []
    id: str = ""
    minimum_banner_season_reward_threshold: int = 0
    name_key: str = ""
    season_division_reference: list[SeasonDivisionReference] = []
    season_league_reference: list[SeasonLeagueReference] = []
    season_reward_table_id: str = ""


class SeasonDivisionDefinition(_Leaf):
    """``SeasonDivisionDefinition`` in the Comlink schema."""

    id: int = 0
    min_power: int = 0
    name_key: str = ""


class SeasonDivisionReference(_Leaf):
    """``SeasonDivisionReference`` in the Comlink schema."""

    id: int = 0


class SeasonDivisionSkillBoundary(_Leaf):
    """``SeasonDivisionSkillBoundary`` in the Comlink schema."""

    division_id: int = 0
    league_id: str = ""
    min_skill: int = 0


class SeasonLeagueDefinition(_Leaf):
    """``SeasonLeagueDefinition`` in the Comlink schema."""

    icon: str = ""
    id: str = ""
    name_key: str = ""
    portrait_frame: str = ""
    rank: int = 0
    sprite: str = ""


class SeasonLeagueReference(_Leaf):
    """``SeasonLeagueReference`` in the Comlink schema."""

    definition_id: str = ""
    promote_condition: int = 0
    promote_condition_table: str = ""
    promote_system: int = 0  # enum SeasonLeaguePromoteSystem
    reward_preview: list[LeagueDivisionRewardPreview] = []


class SeasonRewardTable(_Leaf):
    """``SeasonRewardTable`` in the Comlink schema."""

    id: str = ""
    row: list[SeasonRewardTableRow] = []


class SeasonRewardTableKey(_Leaf):
    """``SeasonRewardTableKey`` in the Comlink schema."""

    division: int = 0
    league: int = 0
    rank: int = 0


class SeasonRewardTableRow(_Leaf):
    """``SeasonRewardTableRow`` in the Comlink schema."""

    detailed_reward: list[BucketItem] = []
    key: SeasonRewardTableKey | None = None
    primary_reward: list[BucketItem] = []


class SeasonStatus(_Leaf):
    """``SeasonStatus`` in the Comlink schema."""

    division: int = 0
    end_time: str = "0"  # int64
    event_instance_id: str = ""
    join_time: str = "0"  # int64
    league: str = ""
    losses: int = 0
    rank: int = 0
    remove: bool = False
    season_id: str = ""
    season_points: int = 0
    wins: int = 0


class SegmentedContent(_Leaf):
    """``SegmentedContent`` in the Comlink schema."""

    segments: list[ContentSegment] = []


class SegmentedContentResponse(_Leaf):
    """The ``/getSegmentedContent`` response."""

    content: SegmentedContent | None = None


class ServerProperty(_Leaf):
    """``ServerProperty`` in the Comlink schema."""

    key: str = ""
    value: str = ""


class Skill(_Leaf):
    """``Skill`` in the Comlink schema."""

    id: str = ""
    tier: int = 0


class SkillDefinition(_Leaf):
    """``SkillDefinition`` in the Comlink schema."""

    ability_reference: str = ""
    icon_key: str = ""
    id: str = ""
    is_zeta: bool = False
    name_key: str = ""
    omicron_mode: int = 0  # enum OmicronMode
    skill_type: int = 0  # enum SkillType
    tier: list[SkillTierDefinition] = []


class SkillDefinitionReference(_Leaf):
    """``SkillDefinitionReference`` in the Comlink schema."""

    required_rarity: int = 0  # enum Rarity
    required_relic_tier: int = 0  # enum RelicTier
    required_tier: int = 0  # enum UnitTier
    skill_id: str = ""


class SkillTierDefinition(_Leaf):
    """``SkillTierDefinition`` in the Comlink schema."""

    is_omicron_tier: bool = False
    is_zeta_tier: bool = False
    power_override_tag: str = ""
    recipe_id: str = ""
    required_unit_level: int = 0
    required_unit_rarity: int = 0  # enum Rarity
    required_unit_relic_tier: int = 0  # enum RelicTier
    required_unit_tier: int = 0  # enum UnitTier


class SkillUpgrade(_Leaf):
    """``SkillUpgrade`` in the Comlink schema."""

    id: str = ""
    tier: int = 0
    unlocked: bool = False


class SocialStatus(_Leaf):
    """``SocialStatus`` in the Comlink schema."""

    chat_icons: list[SocialStatusIcon] = []
    chat_portraits: list[SocialStatusPortrait] = []
    chat_titles: list[SocialStatusTitle] = []
    guild_color: list[SocialStatusGuildBannerColor] = []
    guild_logo: list[SocialStatusGuildBannerLogo] = []


class SocialStatusGuildBannerColor(_Leaf):
    """``SocialStatusGuildBannerColor`` in the Comlink schema."""

    guild_banner_color_id: str = ""
    id: int = 0


class SocialStatusGuildBannerLogo(_Leaf):
    """``SocialStatusGuildBannerLogo`` in the Comlink schema."""

    guild_banner_logo_id: str = ""
    id: int = 0


class SocialStatusIcon(_Leaf):
    """``SocialStatusIcon`` in the Comlink schema."""

    id: int = 0
    texture: str = ""


class SocialStatusPortrait(_Leaf):
    """``SocialStatusPortrait`` in the Comlink schema."""

    id: int = 0
    player_portrait_id: str = ""


class SocialStatusTitle(_Leaf):
    """``SocialStatusTitle`` in the Comlink schema."""

    id: int = 0
    player_title_id: str = ""


class Squad(_Leaf):
    """``Squad`` in the Comlink schema."""

    cell: list[SquadCell] = []
    datacron: DatacronBattleStat | None = None
    expire_time: str = "0"  # int64
    last_save_time: str = "0"  # int64
    squad_type: int = 0  # enum SquadType
    support_inherit_from_definition_id: str = ""
    targeting_set_id: str = ""
    targeting_tactic: int = 0  # enum BattleTargetingTactic


class SquadCell(_Leaf):
    """``SquadCell`` in the Comlink schema."""

    cell_index: int = 0
    crew_battle_stat: list[UnitBattleStat] = []
    forced_unit_era_level: int = 0
    inherit_from_definition_id: str = ""
    message_reticle: str = ""
    overkill_item: bool = False
    progress_item: bool = False
    selectable: bool = False
    squad_unit_type: int = 0  # enum SquadUnitType
    unit_battle_stat: UnitBattleStat | None = None
    unit_def_id: str = ""
    unit_id: str = ""
    unit_state: BattleUnitState | None = None


class StarterGuildDef(_Leaf):
    """``StarterGuildDef`` in the Comlink schema."""

    allowed_raid_campaign_id: list[str] = []
    allowed_raid_id: list[str] = []
    banner_color_id: str = ""
    banner_logo_id: str = ""
    external_message_key: str = ""
    guild_type: str = ""
    message_key: str = ""
    name_key: str = ""
    sub_name_key: str = ""


class Stat(_Leaf):
    """``Stat`` in the Comlink schema."""

    scalar: str = "0"  # int64
    stat_value_decimal: str = "0"  # int64
    ui_display_override_value: str = "0"  # int64
    unit_stat_id: int = 0  # enum UnitStat
    unscaled_decimal_value: str = "0"  # int64


class StatDef(_Leaf):
    """``StatDef`` in the Comlink schema."""

    stat: list[Stat] = []


class StatMod(_Leaf):
    """``StatMod`` in the Comlink schema."""

    bonus_quantity: int = 0
    converted_item: BucketItem | None = None
    definition_id: str = ""
    id: str = ""
    level: int = 0
    level_cost: CurrencyItem | None = None
    locked: bool = False
    primary_stat: StatModStat | None = None
    remove_cost: CurrencyItem | None = None
    rerolled_count: int = 0
    secondary_stat: list[StatModStat] = []
    sell_value: CurrencyItem | None = None
    tier: int = 0  # enum StatModTier
    xp: int = 0


class StatModDefinition(_Leaf):
    """``StatModDefinition`` in the Comlink schema."""

    action_link_lookup: list[LookupActionLink] = []
    desc_key: str = ""
    id: str = ""
    level_table_id: str = ""
    mission_lookup: list[LookupMission] = []
    name_key: str = ""
    overclock_recipe_table_id: str = ""
    promotion_id: str = ""
    promotion_recipe_id: str = ""
    raid_immediate_lookup: list[LookupMission] = []
    raid_lookup: list[LookupMission] = []
    rarity: int = 0  # enum Rarity
    reroll_cap_table_id: str = ""
    set_id: str = ""
    slot: int = 0  # enum StatModSlot
    tier_up_recipe_table_id: str = ""


class StatModSetBonus(_Leaf):
    """``StatModSetBonus`` in the Comlink schema."""

    ability_id: list[str] = []
    stat: Stat | None = None


class StatModSetDefinition(_Leaf):
    """``StatModSetDefinition`` in the Comlink schema."""

    complete_bonus: StatModSetBonus | None = None
    icon: str = ""
    id: str = ""
    max_level_bonus: StatModSetBonus | None = None
    name: str = ""
    overclock_bonus: StatModSetBonus | None = None
    set_count: int = 0


class StatModStat(_Leaf):
    """``StatModStat`` in the Comlink schema."""

    roll: list[str] = []
    stat: Stat | None = None
    stat_roller_bounds_max: str = "0"  # int64
    stat_roller_bounds_min: str = "0"  # int64
    stat_rolls: int = 0
    unscaled_roll_value: list[str] = []  # int64


class StatProgression(_Leaf):
    """``StatProgression`` in the Comlink schema."""

    id: str = ""
    operation: int = 0  # enum OperationType
    stat: StatDef | None = None


class StatValueRange(_Leaf):
    """``StatValueRange`` in the Comlink schema."""

    battle_stat: int = 0  # enum BattleUnitStateStat
    max: StatValueRangeNumber | None = None
    min: StatValueRangeNumber | None = None
    stat: int = 0  # enum UnitStat


class StatValueRangeNumber(_Leaf):
    """``StatValueRangeNumber`` in the Comlink schema."""

    inclusive: bool = False
    value: int = 0


class StorePromoDialog(_Leaf):
    """``StorePromoDialog`` in the Comlink schema."""

    button_key: str = ""
    description_texture: str = ""
    show_price: bool = False
    store_item_id: str = ""


class SummonStatTable(_Leaf):
    """``SummonStatTable`` in the Comlink schema."""

    rarity: int = 0  # enum Rarity
    stat_table: str = ""


class SystemModifier(_Leaf):
    """``SystemModifier`` in the Comlink schema."""

    action_link: ActionLink | None = None
    additional_item_modifier: AdditionalItemModifier | None = None
    desc_key: str = ""
    id: str = ""
    location: list[ModifierLocation] = []
    scale_item_modifier: ScaleItemModifier | None = None


class Table(_Leaf):
    """``Table`` in the Comlink schema."""

    id: str = ""
    row: list[TableRow] = []


class TableRow(_Leaf):
    """``TableRow`` in the Comlink schema."""

    key: str = ""
    value: str = ""


class TagTier(_Leaf):
    """``TagTier`` in the Comlink schema."""

    tag: str = ""
    tier: int = 0


class TargetedStat(_Leaf):
    """``TargetedStat`` in the Comlink schema."""

    stat: Stat | None = None
    target_rule_id: str = ""


class TargetingSet(_Leaf):
    """``TargetingSet`` in the Comlink schema."""

    id: str = ""
    weight: list[TargetingWeight] = []


class TargetingWeight(_Leaf):
    """``TargetingWeight`` in the Comlink schema."""

    param: str = ""
    type: str = ""
    value_decimal: int = 0


class TerritoryBattleConflictZoneDefinition(_Leaf):
    """``TerritoryBattleConflictZoneDefinition`` in the Comlink schema."""

    alternate_chase_icon: bool = False
    combat_type: int = 0  # enum CombatType
    conflict_image: str = ""
    flip_chase_icon_x: bool = False
    flip_chase_icon_y: bool = False
    force_alignment: int = 0  # enum ForceAlignment
    is_bonus: bool = False
    is_newest_bonus_zone: bool = False
    territory_battle_zone_unit_type: int = 0  # enum TerritoryBattleZoneUnitType
    victory_point_rewards: list[TerritoryRewardBracket] = []
    zone_definition: TerritoryZoneDefinition | None = None


class TerritoryBattleDefinition(_Leaf):
    """``TerritoryBattleDefinition`` in the Comlink schema."""

    bonus_zone_definition: list[TerritoryBonusZoneDefinition] = []
    command_notification_cooldown_duration: int = 0
    conflict_zone_definition: list[TerritoryBattleConflictZoneDefinition] = []
    covert_zone_definition: list[TerritoryCovertZoneDefinition] = []
    description_key: str = ""
    detail_image: str = ""
    dynamic_description: list[DynamicDescription] = []
    environment_name_key: str = ""
    environment_prefab: str = ""
    force_alignment: int = 0  # enum ForceAlignment
    granted_abilities: list[MissionGrantedAbility] = []
    icon_prefab: str = ""
    id: str = ""
    info_image: str = ""
    local_notifications: list[TerritoryLocalNote] = []
    min_member_level_for_commanding_guild: int = 0  # enum GuildMemberLevel
    minimap_prefab: str = ""
    name_key: str = ""
    prefab_name: str = ""
    rank_reward_preview: list[RankRewardPreview] = []
    recon_zone_definition: list[TerritoryReconZoneDefinition] = []
    round_count: int = 0
    round_duration: str = "0"  # int64
    round_tally_duration: int = 0
    search_image: str = ""
    stat_category: list[TerritoryMapStatCategory] = []
    strike_zone_definition: list[TerritoryStrikeZoneDefinition] = []
    territory_battle_version_3: bool = msgspec.field(default=False, name="territoryBattleVersion_3")
    territory_category: str = ""


class TerritoryBattlePlayerStatus(_Leaf):
    """``TerritoryBattlePlayerStatus`` in the Comlink schema."""

    datacron_status: list[TerritoryPlayerDatacronStatus] = []
    unit_status: list[TerritoryPlayerUnitStatus] = []
    zone_status: list[TerritoryPlayerZoneStatus] = []


class TerritoryBattleResult(_Leaf):
    """``TerritoryBattleResult`` in the Comlink schema."""

    definition_id: str = ""
    end_time: str = "0"  # int64
    final_stat: list[TerritoryMapStat] = []
    instance_id: str = ""
    start_time: str = "0"  # int64
    total_stars: str = "0"  # int64


class TerritoryBattleStatus(_Leaf):
    """``TerritoryBattleStatus`` in the Comlink schema."""

    channel_id: str = ""
    conflict_zone_status: list[TerritoryConflictZoneStatus] = []
    covert_zone_status: list[TerritoryCovertZoneStatus] = []
    current_round: int = 0
    current_round_end_time: str = "0"  # int64
    current_stat: list[TerritoryMapStat] = []
    definition_id: str = ""
    instance_id: str = ""
    last_command_notification_time: str = "0"  # int64
    map_completed_early: bool = False
    player_status: TerritoryBattlePlayerStatus | None = None
    recon_zone_status: list[TerritoryReconZoneStatus] = []
    selected: bool = False
    strike_zone_status: list[TerritoryStrikeZoneStatus] = []


class TerritoryBonusZoneDefinition(_Leaf):
    """``TerritoryBonusZoneDefinition`` in the Comlink schema."""

    linked_bonus_conflict_id: str = ""
    zone_definition: TerritoryZoneDefinition | None = None


class TerritoryConflictZoneStatus(_Leaf):
    """``TerritoryConflictZoneStatus`` in the Comlink schema."""

    zone_status: TerritoryZoneStatus | None = None


class TerritoryCovertZoneDefinition(_Leaf):
    """``TerritoryCovertZoneDefinition`` in the Comlink schema."""

    campaign_element_identifier: CampaignElementIdentifier | None = None
    combat_type: int = 0  # enum CombatType
    disable_reward_on_map: bool = False
    victory_reward: list[BucketItem] = []
    zone_definition: TerritoryZoneDefinition | None = None


class TerritoryCovertZoneStatus(_Leaf):
    """``TerritoryCovertZoneStatus`` in the Comlink schema."""

    players_participated: int = 0
    successful_attempts: int = 0
    zone_status: TerritoryZoneStatus | None = None


class TerritoryGuildProfile(_Leaf):
    """``TerritoryGuildProfile`` in the Comlink schema."""

    banner_color_id: str = ""
    banner_logo_id: str = ""
    guild_galactic_power: str = "0"  # int64
    id: str = ""
    logo_background: str = ""
    name: str = ""


class TerritoryLocalNote(_Leaf):
    """``TerritoryLocalNote`` in the Comlink schema."""

    final_match_only: bool = False
    message_key: str = ""
    opted_in: bool = False
    per_sub_phase_round_end: bool = False
    phase: int = 0  # enum TerritoryMapPhase
    phase_time_offset_seconds: int = 0
    title_key: str = ""


class TerritoryMapStat(_Leaf):
    """``TerritoryMapStat`` in the Comlink schema."""

    map_stat_id: str = ""
    player_stat: list[TerritoryPlayerStat] = []


class TerritoryMapStatCategory(_Leaf):
    """``TerritoryMapStatCategory`` in the Comlink schema."""

    id: str = ""
    name_key: str = ""


class TerritoryPlayerDatacronStatus(_Leaf):
    """``TerritoryPlayerDatacronStatus`` in the Comlink schema."""

    datacron_id: str = ""
    deployed_zone_id: str = ""


class TerritoryPlayerStat(_Leaf):
    """``TerritoryPlayerStat`` in the Comlink schema."""

    covert_zone_result: list[TerritoryStatCovertZoneResult] = []
    member_id: str = ""
    score: str = "0"  # int64


class TerritoryPlayerUnitStatus(_Leaf):
    """``TerritoryPlayerUnitStatus`` in the Comlink schema."""

    deployed_zone_id: str = ""
    unit_id: str = ""


class TerritoryPlayerZoneStatus(_Leaf):
    """``TerritoryPlayerZoneStatus`` in the Comlink schema."""

    attempt: int = 0
    zone_id: str = ""


class TerritoryReconPlatoonDefinition(_Leaf):
    """``TerritoryReconPlatoonDefinition`` in the Comlink schema."""

    id: str = ""
    name_key: str = ""
    reward: TerritoryReward | None = None
    squad: list[TerritoryReconSquadDefinition] = []


class TerritoryReconSquadDefinition(_Leaf):
    """``TerritoryReconSquadDefinition`` in the Comlink schema."""

    id: str = ""
    name_key: str = ""


class TerritoryReconZoneDefinition(_Leaf):
    """``TerritoryReconZoneDefinition`` in the Comlink schema."""

    ability_image: str = ""
    ability_long_desc_key: str = ""
    ability_short_desc_key: str = ""
    combat_type: int = 0  # enum CombatType
    goal_desc_key: str = ""
    goal_image: str = ""
    granted_abilities: list[MissionGrantedAbility] = []
    platoon_definition: list[TerritoryReconPlatoonDefinition] = []
    reward_desc_key: str = ""
    strategic_abilities: list[MissionGrantedAbility] = []
    sub_title_key: str = ""
    territory_battle_zone_unit_type: int = 0  # enum TerritoryBattleZoneUnitType
    unit_rarity: int = 0  # enum Rarity
    unit_relic_tier: int = 0  # enum RelicTier
    zone_definition: TerritoryZoneDefinition | None = None


class TerritoryReconZonePlatoon(_Leaf):
    """``TerritoryReconZonePlatoon`` in the Comlink schema."""

    id: str = ""
    squad: list[TerritoryReconZoneSquad] = []


class TerritoryReconZoneSquad(_Leaf):
    """``TerritoryReconZoneSquad`` in the Comlink schema."""

    id: str = ""
    unit: list[TerritoryReconZoneUnit] = []


class TerritoryReconZoneStatus(_Leaf):
    """``TerritoryReconZoneStatus`` in the Comlink schema."""

    platoon: list[TerritoryReconZonePlatoon] = []
    zone_status: TerritoryZoneStatus | None = None


class TerritoryReconZoneUnit(_Leaf):
    """``TerritoryReconZoneUnit`` in the Comlink schema."""

    level: int = 0
    member_id: str = ""
    tier: int = 0  # enum UnitTier
    unit_identifier: str = ""
    unit_relic_tier: int = 0  # enum RelicTier


class TerritoryReward(_Leaf):
    """``TerritoryReward`` in the Comlink schema."""

    reward_id: str = ""
    type: int = 0  # enum TerritoryRewardType
    value: str = "0"  # int64


class TerritoryRewardBracket(_Leaf):
    """``TerritoryRewardBracket`` in the Comlink schema."""

    galactic_score_requirement: str = "0"  # int64
    reward: TerritoryReward | None = None
    victory_point_reward: int = 0


class TerritoryStatCovertZoneResult(_Leaf):
    """``TerritoryStatCovertZoneResult`` in the Comlink schema."""

    covert_zone_id: str = ""
    result: int = 0  # enum TerritoryCovertMissionResult


class TerritoryStrikeZoneDefinition(_Leaf):
    """``TerritoryStrikeZoneDefinition`` in the Comlink schema."""

    campaign_element_identifier: CampaignElementIdentifier | None = None
    combat_type: int = 0  # enum CombatType
    encounter_reward_table_id: str = ""
    zone_definition: TerritoryZoneDefinition | None = None


class TerritoryStrikeZoneStatus(_Leaf):
    """``TerritoryStrikeZoneStatus`` in the Comlink schema."""

    players_participated: int = 0
    zone_status: TerritoryZoneStatus | None = None


class TerritoryTournamentConflictZoneDefinition(_Leaf):
    """``TerritoryTournamentConflictZoneDefinition`` in the Comlink schema."""

    combat_type: int = 0  # enum CombatType
    victory_point_rewards: list[TerritoryRewardBracket] = []
    zone_definition: TerritoryZoneDefinition | None = None


class TerritoryTournamentDailyRewardTable(_Leaf):
    """``TerritoryTournamentDailyRewardTable`` in the Comlink schema."""

    row: list[TerritoryTournamentDailyRewardTableRow] = []


class TerritoryTournamentDailyRewardTableRow(_Leaf):
    """``TerritoryTournamentDailyRewardTableRow`` in the Comlink schema."""

    detailed_reward: list[BucketItem] = []
    division: int = 0
    league: int = 0
    primary_reward: list[BucketItem] = []


class TerritoryTournamentDefinition(_Leaf):
    """``TerritoryTournamentDefinition`` in the Comlink schema."""

    complete_rank_reward_preview: list[RankRewardPreview] = []
    conflict_zone_definition: list[TerritoryTournamentConflictZoneDefinition] = []
    defensive_character_deploy_warning_threshold: float = 0.0
    defensive_ship_deploy_warning_threshold: float = 0.0
    description_key: str = ""
    detail_image: str = ""
    duel_zone_definition: list[TerritoryTournamentDuelZoneDefinition] = []
    dynamic_description: list[DynamicDescription] = []
    granted_abilities: list[MissionGrantedAbility] = []
    icon_prefab: str = ""
    id: str = ""
    local_notifications: list[TerritoryLocalNote] = []
    match_count: int = 0
    matchmaking_duration: int = 0
    minimap_prefab: str = ""
    minimum_banner_event_reward_threshold: int = 0
    minimum_banner_round_reward_threshold: int = 0
    name_key: str = ""
    no_join_duration: int = 0
    prefab_name: str = ""
    restrict_setup_during_attack_phase: bool = False
    round_count: int = 0
    round_reward_preview: list[RankRewardPreview] = []
    round_season_reward_table_id: str = ""
    round_tally_duration: int = 0
    saved_squad_config_id: str = ""
    season_points_per_banner_percent: int = 0
    territory_category: str = ""


class TerritoryTournamentDivisionDefinition(_Leaf):
    """``TerritoryTournamentDivisionDefinition`` in the Comlink schema."""

    icon: str = ""
    id: int = 0
    name_key: str = ""


class TerritoryTournamentDuelZoneDefinition(_Leaf):
    """``TerritoryTournamentDuelZoneDefinition`` in the Comlink schema."""

    battle_environments: list[Environment] = []
    defense_entry_category_allowed: EntryCategoryAllowed | None = None
    duel_detail: str = ""
    duel_image: str = ""
    duel_requirement: str = ""
    entry_category_allowed: EntryCategoryAllowed | None = None
    point_structure: TerritoryWarPointStructure | None = None
    save_squad_zone_number: int = 0
    zone_definition: TerritoryZoneDefinition | None = None


class TerritoryTournamentLeagueDefinition(_Leaf):
    """``TerritoryTournamentLeagueDefinition`` in the Comlink schema."""

    blank_icon: str = ""
    icon: str = ""
    id: str = ""
    name_key: str = ""
    portrait_frame: str = ""
    rank: int = 0
    sprite: str = ""


class TerritoryWarConflictZoneDefinition(_Leaf):
    """``TerritoryWarConflictZoneDefinition`` in the Comlink schema."""

    battle_environments: list[Environment] = []
    combat_type: int = 0  # enum CombatType
    complete_zone_reward: TerritoryReward | None = None
    complete_zone_reward_per_defensive_squad: TerritoryReward | None = None
    conflict_detail: str = ""
    conflict_image: str = ""
    conflict_requirement: str = ""
    defense_entry_category_allowed: EntryCategoryAllowed | None = None
    deploy_defensive_squad_reward: TerritoryReward | None = None
    entry_category_allowed: EntryCategoryAllowed | None = None
    offensive_win_reward: TerritoryReward | None = None
    point_structure: TerritoryWarPointStructure | None = None
    zone_definition: TerritoryZoneDefinition | None = None


class TerritoryWarConflictZoneStatus(_Leaf):
    """``TerritoryWarConflictZoneStatus`` in the Comlink schema."""

    defeated_squad_count: int = 0
    squad_capacity: int = 0
    squad_count: int = 0
    war_squad: list[TerritoryWarSquad] = []
    zone_status: TerritoryZoneStatus | None = None


class TerritoryWarDefinition(_Leaf):
    """``TerritoryWarDefinition`` in the Comlink schema."""

    command_notification_cooldown_duration: int = 0
    default_character_battle_environments: list[Environment] = []
    default_ship_battle_environments: list[Environment] = []
    defensive_character_deploy_warning_threshold: float = 0.0
    defensive_ship_deploy_warning_threshold: float = 0.0
    description_key: str = ""
    detail_image: str = ""
    dynamic_description: list[DynamicDescription] = []
    first_reward_preview: list[RankRewardPreview] = []
    granted_abilities: list[MissionGrantedAbility] = []
    hide_leaderboard: bool = False
    icon_prefab: str = ""
    id: str = ""
    join_event_action_cap_key: str = ""
    leaderboard_key: str = ""
    local_notifications: list[TerritoryLocalNote] = []
    map_type_name_key: str = ""
    matchmaking_duration: int = 0
    max_participants: int = 0
    min_member_level_for_commanding_guild: int = 0  # enum GuildMemberLevel
    min_member_level_for_reporting_opponent: int = 0  # enum GuildMemberLevel
    min_participants: int = 0
    min_player_score_requirement: int = 0
    min_score_requirement: str = "0"  # int64
    minimap_prefab: str = ""
    name_key: str = ""
    prefab_name: str = ""
    recon_zone_definition: list[TerritoryReconZoneDefinition] = []
    restrict_setup_during_attack_phase: bool = False
    reward_structure: int = 0  # enum TerritoryRewardStructure
    round_count: int = 0
    round_tally_duration: int = 0
    second_reward_preview: list[RankRewardPreview] = []
    setup_duration: int = 0
    show_timer_on_event: bool = False
    stat_category: list[TerritoryMapStatCategory] = []
    terrain_prefab_name: str = ""
    unique_join_id: str = ""
    war_conflict_zone_definition: list[TerritoryWarConflictZoneDefinition] = []


class TerritoryWarGuildStatus(_Leaf):
    """``TerritoryWarGuildStatus`` in the Comlink schema."""

    conflict_status: list[TerritoryWarConflictZoneStatus] = []
    profile: TerritoryGuildProfile | None = None
    recon_status: list[TerritoryReconZoneStatus] = []


class TerritoryWarParticipant(_Leaf):
    """``TerritoryWarParticipant`` in the Comlink schema."""

    eligible: bool = False
    join_time: str = "0"  # int64
    member_id: str = ""
    power: int = 0


class TerritoryWarPlayerStatus(_Leaf):
    """``TerritoryWarPlayerStatus`` in the Comlink schema."""

    datacron_roster: list[DatacronBattleStat] = []
    datacron_status: list[TerritoryPlayerDatacronStatus] = []
    unit_status: list[TerritoryPlayerUnitStatus] = []
    war_roster: list[UnitBattleStat] = []


class TerritoryWarPointStructure(_Leaf):
    """``TerritoryWarPointStructure`` in the Comlink schema."""

    complete_zone_reward: TerritoryReward | None = None
    complete_zone_reward_per_defensive_squad: TerritoryReward | None = None
    defend_defeat_bonus: list[GraduatingTerritoryReward] = []
    deploy_defensive_squad_reward: TerritoryReward | None = None
    empty_squad_slot_bonus: TerritoryReward | None = None
    enemy_defeated_bonus: TerritoryReward | None = None
    first_attack_bonus: TerritoryReward | None = None
    full_health_unit_bonus: TerritoryReward | None = None
    full_protection_unit_bonus: TerritoryReward | None = None
    offensive_win_reward: TerritoryReward | None = None
    surviving_squad_unit_bonus: TerritoryReward | None = None


class TerritoryWarResult(_Leaf):
    """``TerritoryWarResult`` in the Comlink schema."""

    end_time_seconds: str = "0"  # int64
    opponent_guild_profile: TerritoryGuildProfile | None = None
    opponent_score: str = "0"  # int64
    power: int = 0
    score: str = "0"  # int64
    start_time: str = "0"  # int64
    territory_war_id: str = ""


class TerritoryWarSquad(_Leaf):
    """``TerritoryWarSquad`` in the Comlink schema."""

    crew_info: list[UnitTierSummary] = []
    lock_name: str = ""
    player_id: str = ""
    player_name: str = ""
    power: int = 0
    squad: Squad | None = None
    squad_id: str = ""
    squad_status: int = 0  # enum TerritoryWarSquadStatus
    successful_defends: int = 0


class TerritoryWarStatus(_Leaf):
    """``TerritoryWarStatus`` in the Comlink schema."""

    away_guild: TerritoryWarGuildStatus | None = None
    channel_id: str = ""
    current_round: int = 0
    current_round_end_time: str = "0"  # int64
    current_stat: list[TerritoryMapStat] = []
    definition_id: str = ""
    excluded_from_war: bool = False
    has_reported_enemy_guild: bool = False
    home_guild: TerritoryWarGuildStatus | None = None
    instance_id: str = ""
    last_command_notification_time: str = "0"  # int64
    map_completed_early: bool = False
    opted_in_member: list[TerritoryWarParticipant] = []
    opted_in_member_id: list[str] = []
    player_status: TerritoryWarPlayerStatus | None = None


class TerritoryZoneDefinition(_Leaf):
    """``TerritoryZoneDefinition`` in the Comlink schema."""

    description_key: str = ""
    detail_view_icon_override_name: str = ""
    granted_abilities: list[MissionGrantedAbility] = []
    linked_conflict_id: str = ""
    map_icon_override_name: str = ""
    max_attempts_allowed: int = 0
    max_unit_count_per_player: int = 0
    name_key: str = ""
    prefab_name: str = ""
    unlock_requirement: Requirement | None = None
    zone_id: str = ""


class TerritoryZoneStatus(_Leaf):
    """``TerritoryZoneStatus`` in the Comlink schema."""

    channel_id: str = ""
    command_message: str = ""
    command_state: int = 0  # enum TerritoryZoneCommandState
    score: str = "0"  # int64
    zone_id: str = ""
    zone_state: int = 0  # enum TerritoryZoneState


class TimeZoneChangeConfig(_Leaf):
    """``TimeZoneChangeConfig`` in the Comlink schema."""

    allowed_changes_loc_key: str = ""
    allowed_changes_per_period: int = 0
    allowed_changes_reset_loc_key: str = ""
    max_time_zone_change_hours_exclusive: int = 0
    time_zone_change_cooldown_id: str = ""
    time_zone_definition: list[TimeZoneDefinition] = []


class TimeZoneDefinition(_Leaf):
    """``TimeZoneDefinition`` in the Comlink schema."""

    primary: bool = False
    time_zone_offset_minutes: int = 0


class Unit(_Leaf):
    """``Unit`` in the Comlink schema."""

    current_level: int = 0
    current_rarity: int = 0  # enum Rarity
    current_tier: int = 0  # enum UnitTier
    current_xp: int = 0
    definition_id: str = ""
    equipment: list[EquipmentSlot] = []
    equipped_stat_mod: list[StatMod] = []
    equipped_stat_mod_old: list[str] = []
    id: str = ""
    promotion_recipe_reference: str = ""
    purchased_ability_id: list[str] = []
    relic: Relic | None = None
    skill: list[Skill] = []
    unit_stat: StatDef | None = None


class UnitBattleStat(_Leaf):
    """``UnitBattleStat`` in the Comlink schema."""

    action_count_max: int = 0
    action_count_min: int = 0
    battle_stat: StatDef | None = None
    enable_leader_ability: bool = False
    equipment: list[EquipmentSlot] = []
    era_level: int = 0
    level: int = 0
    override_all_stats_multiplier: float = 0.0
    override_all_stats_table: str = ""
    override_stat_multiplier: list[Stat] = []
    purchased_ability_id: list[str] = []
    skill: list[Skill] = []
    skip_stats_overwrite: bool = False
    stat_group_status: list[EraUnitStatGroupStatus] = []
    stat_mod: list[StatMod] = []
    threat_level_override: int = 0  # enum ThreatLevel
    tier: int = 0  # enum UnitTier
    unit_def_id: str = ""
    unit_id: str = ""
    unit_relic_tier: int = 0  # enum RelicTier


class UnitDef(_Leaf):
    """``UnitDef`` in the Comlink schema."""

    action_count_max: int = 0
    action_count_min: int = 0
    associated_event_id: str = ""
    base_id: str = ""
    base_power: int = 0
    base_stat: StatDef | None = None
    basic_attack: Ability | None = None
    basic_attack_ref: AbilityReference | None = None
    battle_portrait_name_key: str = ""
    battle_portrait_prefab: str = ""
    battle_portrait_texture: str = ""
    big: bool = False
    capital_unlock_key: str = ""
    category_id: list[str] = []
    combat_type: int = 0  # enum CombatType
    command_cost: int = 0
    creation_recipe_reference: str = ""
    crew: list[CrewMember] = []
    crew_contribution_table_id: str = ""
    desc_key: str = ""
    effect_icon_priority_override: list[str] = []
    era_thumbnail_name: str = ""
    example_squad: list[RecommendedSquad] = []
    featured_end_time: str = "0"  # int64
    force_alignment: int = 0  # enum ForceAlignment
    grant_start_time: str = "0"  # int64
    hide_in_turn_order: bool = False
    id: str = ""
    leader_ability: Ability | None = None
    leader_ability_ref: AbilityReference | None = None
    legend: bool = False
    limit_break: list[Ability] = []
    limit_break_ref: list[AbilityReference] = []
    loaned_unit: bool = False
    max_level_override: int = 0
    max_rarity: int = 0  # enum Rarity
    mod_recommendation: list[UnitModRecommendation] = []
    name_key: str = ""
    obtainable: bool = False
    obtainable_time: str = "0"  # int64
    primary_stat: str = ""
    primary_unit_stat: int = 0  # enum UnitStat
    promotion_recipe_reference: str = ""
    rarity: int = 0  # enum Rarity
    relic_definition: RelicDefinition | None = None
    require_ultimate_unlock: bool = False
    skill_reference: list[SkillDefinitionReference] = []
    squad_position_priority: int = 0
    stat_progression_id: str = ""
    summon_stat_table: list[SummonStatTable] = []
    threat_level: int = 0  # enum ThreatLevel
    thumb_image_turn_order: str = ""
    thumbnail_name: str = ""
    training_cost_multiplier_override: int = 0
    training_xp_worth_base_value_override: int = 0
    unique_ability: list[Ability] = []
    unique_ability_ref: list[AbilityReference] = []
    unit_class: int = 0  # enum UnitClass
    unit_prefab: str = ""
    unit_tier: list[UnitTierDef] = []
    xp_table_id: str = ""


class UnitDefPreview(_Leaf):
    """``UnitDefPreview`` in the Comlink schema."""

    basic_attack_ref: AbilityReference | None = None
    id: str = ""
    limit_break_ref: list[AbilityReference] = []
    name_key: str = ""
    thumbnail_name: str = ""
    unique_ability_ref: list[AbilityReference] = []


class UnitGuideDefinition(_Leaf):
    """``UnitGuideDefinition`` in the Comlink schema."""

    action_link: str = ""
    action_link_image: str = ""
    activity_id: str = ""
    additional_activation_requirement_id: str = ""
    banner_image: str = ""
    banner_image_subtext_key: str = ""
    campaign_element_identifier: CampaignElementIdentifier | None = None
    character_recommended_entry_category: EntryCategoryAllowed | None = None
    description_key: str = ""
    display_enabled: bool = False
    featured: bool = False
    galactic_legend: bool = False
    hidden_unit_count: int = 0
    in_preview: bool = False
    override_texture: str = ""
    preview_art_image: str = ""
    recommendation_requirement_id: str = ""
    ship_recommended_entry_category: EntryCategoryAllowed | None = None
    subtitle_key: str = ""
    title_key: str = ""
    type: int = 0  # enum UnitGuideActivityType
    unit_base_id: str = ""
    unit_stage_prefab: str = ""
    upcoming_event_key: str = ""


class UnitGuideLayout(_Leaf):
    """``UnitGuideLayout`` in the Comlink schema."""

    id: str = ""
    layout_tier: list[UnitGuideLayoutTier] = []
    tab_title_key: str = ""


class UnitGuideLayoutLine(_Leaf):
    """``UnitGuideLayoutLine`` in the Comlink schema."""

    unit_guide_id: list[str] = []


class UnitGuideLayoutTier(_Leaf):
    """``UnitGuideLayoutTier`` in the Comlink schema."""

    layout_line: list[UnitGuideLayoutLine] = []
    subtitle_key: str = ""
    title_key: str = ""


class UnitModRecommendation(_Leaf):
    """``UnitModRecommendation`` in the Comlink schema."""

    recommendation_set_id: str = ""
    unit_tier: int = 0  # enum UnitTier


class UnitReplacement(_Leaf):
    """``UnitReplacement`` in the Comlink schema."""

    replacement_unit_id: str = ""
    source_unit_id: str = ""


class UnitTierDef(_Leaf):
    """``UnitTierDef`` in the Comlink schema."""

    base_stat: StatDef | None = None
    equipment_set: list[str] = []
    tier: int = 0  # enum UnitTier


class UnitTierSummary(_Leaf):
    """``UnitTierSummary`` in the Comlink schema."""

    base_id: str = ""
    tier: int = 0  # enum UnitTier
    unit_relic_tier: int = 0  # enum RelicTier


class UnitUpgrade(_Leaf):
    """``UnitUpgrade`` in the Comlink schema."""

    ability_descriptive_tag_skill_tier: list[TagTier] = []
    basic_skill_tier: int = 0
    exclude_omicron_skills: bool = False
    exclude_zeta_skills: bool = False
    id: str = ""
    leader_skill_tier: int = 0
    level: int = 0
    rarity: int = 0  # enum Rarity
    relic_tier: int = 0  # enum RelicTier
    skill_override: list[SkillUpgrade] = []
    skill_tier: int = 0
    special_skill_tier: int = 0
    tier: int = 0  # enum UnitTier
    unique_skill_tier: int = 0


class UnlockAnnouncementDefinition(_Leaf):
    """``UnlockAnnouncementDefinition`` in the Comlink schema."""

    feature: str = ""
    interval: int = 0
    message_key: str = ""
    start_offset: int = 0


class WarBracketDef(_Leaf):
    """``WarBracketDef`` in the Comlink schema."""

    max: int = 0
    min: int = 0
    node: list[WarNodeDef] = []


class WarDef(_Leaf):
    """``WarDef`` in the Comlink schema."""

    bracket: list[WarBracketDef] = []
    daily_reset_cap_key: str = ""
    difficulty: int = 0  # enum CampaignNodeDifficulty
    id: str = ""
    node: list[WarNodeDef] = []
    type: int = 0  # enum CombatType


class WarNodeDef(_Leaf):
    """``WarNodeDef`` in the Comlink schema."""

    combat_type: int = 0  # enum CombatType
    id: str = ""
    position: Position | None = None
    type: int = 0  # enum WarNodeType


class XpTable(_Leaf):
    """``XpTable`` in the Comlink schema."""

    id: str = ""
    row: list[XpTableRow] = []


class XpTableRow(_Leaf):
    """``XpTableRow`` in the Comlink schema."""

    index: int = 0
    xp: int = 0
