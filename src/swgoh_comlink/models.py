# coding=utf-8
# GENERATED from the Comlink OpenAPI spec 0.41.1 by .github/scripts/gen_types.py. Do not edit: rerun the generator.
"""Response shapes as ``msgspec.Struct``s, for the clients' ``decode_as=`` argument.

Importing this module needs the optional ``msgspec`` extra. Each class has the same name as its
``TypedDict`` in :mod:`swgoh_comlink.wire`, with snake_case attributes for the camelCase wire keys.

A key Comlink leaves out decodes to the attribute's default, and a key that is not declared here is
dropped. The classes hold for the default ``enums=False``: decoding an ``enums=True`` response fails
on the first ``enum`` attribute. A value marked ``int64`` is a 64-bit integer that Comlink sends as a
string.

* ``/player`` -> :class:`PlayerProfile`
* ``/guild``  -> :class:`Guild`
"""

from __future__ import annotations

from typing import Any

import msgspec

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


class _Model(msgspec.Struct, rename="camel"):
    """A response object: camelCase on the wire, unknown keys ignored."""


class _Leaf(msgspec.Struct, rename="camel", gc=False):
    """A response object that holds only scalars, lists of them and other leaves.

    Such an object cannot be part of a reference cycle unless code builds one by assigning to it, so it is
    left out of garbage collection, which makes decoding large responses cheaper.
    """


class ActionLink(_Leaf):
    """``ActionLink`` in the Comlink schema."""

    link: str = ""
    type: int = 0  # enum ActionLinkType


class AdditionalItemModifier(_Leaf):
    """``AdditionalItemModifier`` in the Comlink schema."""

    added_item: list[BucketItem] = []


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


class CampaignElementIdentifier(_Leaf):
    """``CampaignElementIdentifier`` in the Comlink schema."""

    campaign_id: str = ""
    campaign_map_id: str = ""
    campaign_mission_id: str = ""
    campaign_node_difficulty: int = 0  # enum CampaignNodeDifficulty
    campaign_node_id: str = ""


class CantinaCharacterDialog(_Leaf):
    """``CantinaCharacterDialog`` in the Comlink schema."""

    texture: str = ""


class CharacterDialog(_Leaf):
    """``CharacterDialog`` in the Comlink schema."""

    animations: list[str] = []
    audio_key: str = ""
    character_prefab: str = ""
    layout: str = ""
    use_hologram_effect: bool = False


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


class CurrencyItem(_Leaf):
    """``CurrencyItem`` in the Comlink schema."""

    bonus_quantity: int = 0
    currency: int = 0  # enum CurrencyType
    quantity: str = "0"  # int64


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


class DatacronBattleStat(_Leaf):
    """``DatacronBattleStat`` in the Comlink schema."""

    affix: list[DatacronAffix] = []
    highest_tier_applied: int = 0
    id: str = ""
    set_id: int = 0
    tag: list[str] = []
    template_id: str = ""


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


class EquipmentSlot(_Leaf):
    """``EquipmentSlot`` in the Comlink schema."""

    equipment_id: str = ""
    slot: int = 0


class EraUnitStatus(_Leaf):
    """``EraUnitStatus`` in the Comlink schema."""

    era_level: int = 0
    unit_base_id: str = ""


class Feat(_Leaf):
    """``Feat`` in the Comlink schema."""

    challenge_id: str = ""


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


class GuildEventTracker(_Leaf):
    """``GuildEventTracker`` in the Comlink schema."""

    completed_stars: str = "0"  # int64
    definition_id: str = ""
    end_time: str = "0"  # int64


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
    squad_power: int = 0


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


class GuildStat(_Leaf):
    """``GuildStat`` in the Comlink schema."""

    id: str = ""
    value: str = "0"  # int64


class MandatoryDatacron(_Leaf):
    """``MandatoryDatacron`` in the Comlink schema."""

    min_level: int = 0
    set_id: int = 0
    template_id: str = ""


class MandatoryRosterUnit(_Leaf):
    """``MandatoryRosterUnit`` in the Comlink schema."""

    id: str = ""
    slot: int = 0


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


class PlayerPortrait(_Leaf):
    """``PlayerPortrait`` in the Comlink schema."""

    id: str = ""


class PlayerProfile(_Model):
    """The ``/player`` response."""

    ally_code: str = "0"  # int64
    datacron: list[Datacron] = []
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
    loaned_unit_era_level: int = 0
    local_time_zone_offset_minutes: int = 0
    name: str = ""
    nucleus_id: str = ""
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
    dynamic_messages: list[dict[str, Any]] = []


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


class RaidMember(_Leaf):
    """``RaidMember`` in the Comlink schema."""

    member_attempt: int = 0
    member_progress: str = "0"  # int64
    member_rank: int = 0
    player_id: str = ""


class RankRewardPreview(_Leaf):
    """``RankRewardPreview`` in the Comlink schema."""

    detailed_reward: list[BucketItem] = []
    primary_reward: list[BucketItem] = []
    rank_end: int = 0
    rank_start: int = 0


class Relic(_Leaf):
    """``Relic`` in the Comlink schema."""

    current_tier: int = 0  # enum RelicTier


class Requirement(_Leaf):
    """``Requirement`` in the Comlink schema."""

    desc_key: str = ""
    eval_type: int = 0  # enum EvaluationType
    id: str = ""
    requirement_item: list[RequirementItem] = []


class RequirementItem(_Leaf):
    """``RequirementItem`` in the Comlink schema."""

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


class ScaleItemModifier(_Leaf):
    """``ScaleItemModifier`` in the Comlink schema."""

    scale: int = 0
    target: list[ModifierItem] = []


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


class Skill(_Leaf):
    """``Skill`` in the Comlink schema."""

    id: str = ""
    tier: int = 0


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


class StatModStat(_Leaf):
    """``StatModStat`` in the Comlink schema."""

    roll: list[str] = []
    stat: Stat | None = None
    stat_roller_bounds_max: str = "0"  # int64
    stat_roller_bounds_min: str = "0"  # int64
    stat_rolls: int = 0
    unscaled_roll_value: list[str] = []  # int64


class StorePromoDialog(_Leaf):
    """``StorePromoDialog`` in the Comlink schema."""

    button_key: str = ""
    description_texture: str = ""
    show_price: bool = False
    store_item_id: str = ""


class SystemModifier(_Leaf):
    """``SystemModifier`` in the Comlink schema."""

    action_link: ActionLink | None = None
    additional_item_modifier: AdditionalItemModifier | None = None
    desc_key: str = ""
    id: str = ""
    location: list[ModifierLocation] = []
    scale_item_modifier: ScaleItemModifier | None = None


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


class TerritoryConflictZoneStatus(_Leaf):
    """``TerritoryConflictZoneStatus`` in the Comlink schema."""

    zone_status: TerritoryZoneStatus | None = None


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


class TerritoryMapStat(_Leaf):
    """``TerritoryMapStat`` in the Comlink schema."""

    map_stat_id: str = ""
    player_stat: list[TerritoryPlayerStat] = []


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


class TerritoryStatCovertZoneResult(_Leaf):
    """``TerritoryStatCovertZoneResult`` in the Comlink schema."""

    covert_zone_id: str = ""
    result: int = 0  # enum TerritoryCovertMissionResult


class TerritoryStrikeZoneStatus(_Leaf):
    """``TerritoryStrikeZoneStatus`` in the Comlink schema."""

    players_participated: int = 0
    zone_status: TerritoryZoneStatus | None = None


class TerritoryWarConflictZoneStatus(_Leaf):
    """``TerritoryWarConflictZoneStatus`` in the Comlink schema."""

    defeated_squad_count: int = 0
    squad_capacity: int = 0
    squad_count: int = 0
    war_squad: list[TerritoryWarSquad] = []
    zone_status: TerritoryZoneStatus | None = None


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


class TerritoryZoneStatus(_Leaf):
    """``TerritoryZoneStatus`` in the Comlink schema."""

    channel_id: str = ""
    command_message: str = ""
    command_state: int = 0  # enum TerritoryZoneCommandState
    score: str = "0"  # int64
    zone_id: str = ""
    zone_state: int = 0  # enum TerritoryZoneState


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
    stat_mod: list[StatMod] = []
    threat_level_override: int = 0  # enum ThreatLevel
    tier: int = 0  # enum UnitTier
    unit_def_id: str = ""
    unit_id: str = ""
    unit_relic_tier: int = 0  # enum RelicTier


class UnitTierSummary(_Leaf):
    """``UnitTierSummary`` in the Comlink schema."""

    base_id: str = ""
    tier: int = 0  # enum UnitTier
    unit_relic_tier: int = 0  # enum RelicTier
