# Models API

<!-- GENERATED from the Comlink OpenAPI spec 0.41.1 by .github/scripts/gen_types.py. Do not edit: rerun the generator. -->

The classes in `swgoh_comlink.models`, which you pass as `decode_as` to get objects with attributes
in place of a dictionary. [Typed Responses](../typed-responses.md) explains how to use them; this page
lists what each one holds.

```python
from swgoh_comlink import SwgohComlink, models

with SwgohComlink() as comlink:
    player = comlink.get_player(allycode=245866537, decode_as=models.PlayerProfile)
```

Importing `swgoh_comlink.models` needs the optional `msgspec` extra.

The classes are generated from version 0.41.1 of Comlink's OpenAPI description. There are
334 of them, most of which describe the collections of the game data.

## Responses

The class for a whole response, by Comlink endpoint. The
[table in Typed Responses](../typed-responses.md#decode_as-with-a-generated-model) gives the client
method for each.

| Endpoint               | Class |
|------------------------|-------|
| `/player`              | [`PlayerProfile`](#playerprofile) |
| `/playerArena`         | [`PlayerArenaProfile`](#playerarenaprofile) |
| `/guild`               | [`Guild`](#guild) |
| `/getGuilds`           | [`GuildSearchResults`](#guildsearchresults) |
| `/getLeaderboard`      | [`LeaderboardResponse`](#leaderboardresponse) |
| `/getGuildLeaderboard` | [`GuildLeaderboardResponse`](#guildleaderboardresponse) |
| `/getEvents`           | [`Events`](#events) |
| `/metadata`            | [`GameMetadata`](#gamemetadata) |
| `/data`                | [`GameData`](#gamedata) |
| `/getSegmentedContent` | [`SegmentedContentResponse`](#segmentedcontentresponse) |

## Reading the tables

Each class below has one row per attribute:

- **Attribute** is the name on the model: `player.roster_unit`.
- **Response key** is the key Comlink sends, and the key of the `TypedDict` with the same class name
  in `swgoh_comlink.wire`: `player["rosterUnit"]`.
- **Type** is the attribute's type. A class name links to that class's table. An attribute that
  holds another class directly can be `None`, because Comlink sends `null` for an object that is
  not set. One inside a list cannot.
- **Notes** marks what the type alone does not say:
    - *int64* is a 64-bit integer, which Comlink sends as a string. Convert it with `int()`.
    - *enum* is the number of a member of the named enum. `get_enums()` returns the names.

A key missing from a response leaves the attribute at its default: `""` for a `str` (`"0"` for an
int64), `0` for an `int`, `0.0` for a `float`, `False` for a `bool`, `[]` for a list, `{}` for a `dict`
and `None` for a class.

"Held by" names the classes with an attribute of that type, so you can find where a class sits in a
response.

## Classes

### `Ability`

Held by [`GameData`](#gamedata), [`UnitDef`](#unitdef).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `ability_type` | `abilityType` | `int` | enum `AbilityType` |
| `ai_params` | `aiParams` | [`AbilityAIParams`](#abilityaiparams) or `None` |  |
| `ally_targeting_rule_id` | `allyTargetingRuleId` | `str` |  |
| `always_display_in_battle_ui` | `alwaysDisplayInBattleUi` | `bool` |  |
| `apply_type_tooltip_key` | `applyTypeTooltipKey` | `str` |  |
| `blocked_loc_key` | `blockedLocKey` | `str` |  |
| `blocking_effect_id` | `blockingEffectId` | `str` |  |
| `button_location` | `buttonLocation` | `int` | enum `AbilityButtonLocationType` |
| `confirmation_message` | `confirmationMessage` | [`MessageDialog`](#messagedialog) or `None` |  |
| `cooldown` | `cooldown` | `int` |  |
| `cooldown_type` | `cooldownType` | `int` | enum `AbilityCooldownType` |
| `desc_key` | `descKey` | `str` |  |
| `descriptive_tag` | `descriptiveTag` | `list` of [`EffectTag`](#effecttag) |  |
| `detail_location` | `detailLocation` | `int` | enum `UnitDetailsAbilityLocation` |
| `effect_reference` | `effectReference` | `list` of [`EffectReference`](#effectreference) |  |
| `granted_priority` | `grantedPriority` | `int` |  |
| `hide_cooldown_description` | `hideCooldownDescription` | `bool` |  |
| `highlight_when_ready_in_battle_ui` | `highlightWhenReadyInBattleUi` | `bool` |  |
| `icon` | `icon` | `str` |  |
| `id` | `id` | `str` |  |
| `interacts_with_tag` | `interactsWithTag` | `list` of [`EffectTag`](#effecttag) |  |
| `name_key` | `nameKey` | `str` |  |
| `prefab_name` | `prefabName` | `str` |  |
| `short_desc_key` | `shortDescKey` | `str` |  |
| `stacking_line_override` | `stackingLineOverride` | `str` |  |
| `sub_icon` | `subIcon` | `str` |  |
| `synergy` | `synergy` | [`AbilitySynergy`](#abilitysynergy) or `None` |  |
| `tier` | `tier` | `list` of [`AbilityTier`](#abilitytier) |  |
| `trigger_condition` | `triggerCondition` | `list` of [`BattleCondition`](#battlecondition) |  |
| `ultimate_charge_required` | `ultimateChargeRequired` | `list` of `int` |  |
| `use_as_reinforcement_desc` | `useAsReinforcementDesc` | `bool` |  |
| `visual_target` | `visualTarget` | [`EffectTarget`](#effecttarget) or `None` |  |

### `AbilityAIParams`

Held by [`Ability`](#ability).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `preferred_ally_targeting_rule_id` | `preferredAllyTargetingRuleId` | `str` |  |
| `preferred_ally_targeting_rule_id_list` | `preferredAllyTargetingRuleIdList` | `list` of `str` |  |
| `preferred_enemy_targeting_rule_id` | `preferredEnemyTargetingRuleId` | `str` |  |
| `preferred_enemy_targeting_rule_id_list` | `preferredEnemyTargetingRuleIdList` | `list` of `str` |  |
| `require_ally_targets` | `requireAllyTargets` | `bool` |  |
| `require_enemy_preferred_targets` | `requireEnemyPreferredTargets` | `bool` |  |

### `AbilityDecisionNode`

Held by [`AbilityDecisionTree`](#abilitydecisiontree).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `chance` | `chance` | `str` | int64 |
| `decision_result` | `decisionResult` | [`AbilityDecisionResult`](#abilitydecisionresult) or `None` |  |
| `decision_target` | `decisionTarget` | `int` | enum `AbilityDecisionTarget` |
| `decision_type` | `decisionType` | `int` | enum `AbilityDecisionType` |
| `negate` | `negate` | `bool` |  |
| `param` | `param` | `list` of `str` |  |
| `param_modifier` | `paramModifier` | `int` | enum `AbilityDecisionParamModifier` |
| `target_exclude_self` | `targetExcludeSelf` | `bool` |  |

### `AbilityDecisionResult`

Held by [`AbilityDecisionNode`](#abilitydecisionnode).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `ally_target_id` | `allyTargetId` | `list` of `str` |  |
| `chosen_ability_tag` | `chosenAbilityTag` | `str` |  |
| `decision_result_target` | `decisionResultTarget` | `int` | enum `AbilityDecisionResultTarget` |

### `AbilityDecisionTree`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `ability_decision_node` | `abilityDecisionNode` | `list` of [`AbilityDecisionNode`](#abilitydecisionnode) |  |
| `ability_decision_tree_id` | `abilityDecisionTreeId` | `str` |  |

### `AbilityModifierData`

Held by [`MissionGrantedAbility`](#missiongrantedability).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `battle_side` | `battleSide` | `int` | enum `EffectTargetBattleSide` |
| `icon` | `icon` | `str` |  |
| `tier_key` | `tierKey` | `str` |  |
| `tint` | `tint` | `str` |  |

### `AbilityReference`

Held by [`CampaignNodeMission`](#campaignnodemission), [`UnitDef`](#unitdef), [`UnitDefPreview`](#unitdefpreview).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `ability_id` | `abilityId` | `str` |  |
| `inherit_mapping_id` | `inheritMappingId` | `str` |  |
| `override_always_display_in_battle_ui` | `overrideAlwaysDisplayInBattleUi` | `bool` |  |
| `override_desc_key` | `overrideDescKey` | `str` |  |
| `override_icon` | `overrideIcon` | `str` |  |
| `override_name_key` | `overrideNameKey` | `str` |  |
| `power_additive_tag` | `powerAdditiveTag` | `str` |  |
| `required_rarity` | `requiredRarity` | `int` | enum `Rarity` |
| `required_relic_tier` | `requiredRelicTier` | `int` | enum `RelicTier` |
| `required_skill_tier` | `requiredSkillTier` | `int` |  |
| `required_tier` | `requiredTier` | `int` | enum `UnitTier` |
| `unlock_recipe_id` | `unlockRecipeId` | `str` |  |

### `AbilitySynergy`

Held by [`Ability`](#ability).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `grouped_category_id` | `groupedCategoryId` | `list` of `str` |  |
| `separate_category_id` | `separateCategoryId` | `list` of `str` |  |

### `AbilityTier`

Held by [`Ability`](#ability).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `blocked_loc_key` | `blockedLocKey` | `str` |  |
| `blocking_effect_id` | `blockingEffectId` | `str` |  |
| `cooldown_max_override` | `cooldownMaxOverride` | `int` |  |
| `desc_key` | `descKey` | `str` |  |
| `effect_reference` | `effectReference` | `list` of [`EffectReference`](#effectreference) |  |
| `interacts_with_tag` | `interactsWithTag` | `list` of [`EffectTag`](#effecttag) |  |
| `upgrade_desc_key` | `upgradeDescKey` | `str` |  |

### `ActionLink`

Held by [`Challenge`](#challenge), [`ChallengeTask`](#challengetask), [`ContextualMessage`](#contextualmessage), [`LookupActionLink`](#lookupactionlink), [`RecommendedSquad`](#recommendedsquad), [`SystemModifier`](#systemmodifier).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `link` | `link` | `str` |  |
| `type` | `type` | `int` | enum `ActionLinkType` |

### `AdditionalItemModifier`

Held by [`SystemModifier`](#systemmodifier).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `added_item` | `addedItem` | `list` of [`BucketItem`](#bucketitem) |  |

### `ArtifactDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `description_key` | `descriptionKey` | `str` |  |
| `granted_ability` | `grantedAbility` | `list` of [`MissionGrantedAbility`](#missiongrantedability) |  |
| `id` | `id` | `str` |  |
| `name_key` | `nameKey` | `str` |  |
| `power_level` | `powerLevel` | `int` |  |
| `targeted_stat` | `targetedStat` | `list` of [`TargetedStat`](#targetedstat) |  |
| `texture` | `texture` | `str` |  |
| `tier_id` | `tierId` | `str` |  |

### `ArtifactTierDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `icon_key` | `iconKey` | `str` |  |
| `id` | `id` | `str` |  |
| `name_key` | `nameKey` | `str` |  |
| `rarity` | `rarity` | `int` | enum `Rarity` |

### `BannerIncrement`

Held by [`EraArenaPointStructure`](#eraarenapointstructure).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `increment_amount` | `incrementAmount` | `int` |  |
| `increment_percent` | `incrementPercent` | `int` |  |

### `BattleCondition`

Held by [`Ability`](#ability), [`Effect`](#effect).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `condition_type` | `conditionType` | `int` | enum `ConditionType` |
| `condition_value` | `conditionValue` | `str` |  |
| `priority` | `priority` | `int` |  |

### `BattleDetails`

Held by [`ConquestMission`](#conquestmission).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `audio_key` | `audioKey` | `str` |  |
| `auto_battle_enabled` | `autoBattleEnabled` | `bool` |  |
| `battle_duration_limit` | `battleDurationLimit` | `str` | int64 |
| `battle_encounter` | `battleEncounter` | `list` of [`CampaignNodeEncounter`](#campaignnodeencounter) |  |
| `battle_speed_adjustable` | `battleSpeedAdjustable` | `bool` |  |
| `combat_type` | `combatType` | `int` | enum `CombatType` |
| `entry_category_allowed` | `entryCategoryAllowed` | [`EntryCategoryAllowed`](#entrycategoryallowed) or `None` |  |
| `granted_ability` | `grantedAbility` | `list` of [`MissionGrantedAbility`](#missiongrantedability) |  |
| `id` | `id` | `str` |  |
| `pve_datacron_allowed` | `pveDatacronAllowed` | `bool` |  |
| `retreat_enabled` | `retreatEnabled` | `bool` |  |

### `BattleEnvironment`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `audio_package` | `audioPackage` | `list` of `str` |  |
| `prefab` | `prefab` | `str` |  |

### `BattleUnitAbilityState`

Held by [`BattleUnitState`](#battleunitstate).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `ability_id` | `abilityId` | `str` |  |
| `cooldown` | `cooldown` | `int` |  |

### `BattleUnitState`

Held by [`GuildRaidStatus`](#guildraidstatus), [`SquadCell`](#squadcell).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `ability_state` | `abilityState` | `list` of [`BattleUnitAbilityState`](#battleunitabilitystate) |  |
| `battle_context_max_shield` | `battleContextMaxShield` | `str` | int64 |
| `current_health` | `currentHealth` | `str` | int64 |
| `current_shield` | `currentShield` | `str` | int64 |
| `has_fled` | `hasFled` | `bool` |  |
| `health_percent` | `healthPercent` | `str` |  |
| `is_commander` | `isCommander` | `bool` |  |
| `is_deployed` | `isDeployed` | `bool` |  |
| `is_unscathed` | `isUnscathed` | `bool` |  |
| `max_health` | `maxHealth` | `str` | int64 |
| `max_shield` | `maxShield` | `str` | int64 |
| `overkill_damage` | `overkillDamage` | `str` | int64 |
| `overkill_item` | `overkillItem` | `bool` |  |
| `progress_item` | `progressItem` | `bool` |  |
| `shield_percent` | `shieldPercent` | `str` |  |
| `turn_percent` | `turnPercent` | `str` |  |
| `unit_id` | `unitId` | `str` |  |

### `BucketItem`

Held by [`AdditionalItemModifier`](#additionalitemmodifier), [`CampaignMap`](#campaignmap), [`CampaignMissionEnemyPreview`](#campaignmissionenemypreview), [`CampaignNode`](#campaignnode), [`CampaignNodeMission`](#campaignnodemission), [`Challenge`](#challenge), [`ConditionalBucket`](#conditionalbucket), [`ConquestMission`](#conquestmission) and 20 more.

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `max_quantity` | `maxQuantity` | `int` |  |
| `min_quantity` | `minQuantity` | `int` |  |
| `preview_priority` | `previewPriority` | `int` |  |
| `primary_reward` | `primaryReward` | `bool` |  |
| `rarity` | `rarity` | `int` | enum `Rarity` |
| `stat_mod` | `statMod` | [`StatMod`](#statmod) or `None` |  |
| `type` | `type` | `int` | enum `ItemType` |
| `unit_level` | `unitLevel` | `int` |  |
| `unit_tier` | `unitTier` | `int` | enum `UnitTier` |

### `CachedRaidRewards`

Held by [`GuildRaidResult`](#guildraidresult), [`GuildRaidStatus`](#guildraidstatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `immediate_regular_rank_reward_preview` | `immediateRegularRankRewardPreview` | `list` of [`RankRewardPreview`](#rankrewardpreview) |  |
| `rank_reward_preview` | `rankRewardPreview` | `list` of [`RankRewardPreview`](#rankrewardpreview) |  |

### `CalendarCategoryDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `sort_order` | `sortOrder` | `int` |  |
| `text_key` | `textKey` | `str` |  |
| `unlimited` | `unlimited` | `bool` |  |

### `CalendarExpiry`

Held by [`DailyLoginRewardDefinition`](#dailyloginrewarddefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `duration` | `duration` | `str` | int64 |
| `end_time` | `endTime` | `str` | int64 |
| `expiry_requirement` | `expiryRequirement` | [`Requirement`](#requirement) or `None` |  |

### `CalendarVisuals`

Held by [`DailyLoginRewardDefinition`](#dailyloginrewarddefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `background` | `background` | `str` |  |
| `button` | `button` | `str` |  |

### `Campaign`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `campaign_map` | `campaignMap` | `list` of [`CampaignMap`](#campaignmap) |  |
| `campaign_type` | `campaignType` | `int` | enum `CampaignType` |
| `daily_battle_cap_key` | `dailyBattleCapKey` | `str` |  |
| `description_key` | `descriptionKey` | `str` |  |
| `entry_category_allowed` | `entryCategoryAllowed` | [`EntryCategoryAllowed`](#entrycategoryallowed) or `None` |  |
| `grind_enabled` | `grindEnabled` | `bool` |  |
| `id` | `id` | `str` |  |
| `image` | `image` | `str` |  |
| `name_key` | `nameKey` | `str` |  |
| `progress` | `progress` | `int` | enum `CampaignElementProgress` |
| `unlock_requirement_localization_key` | `unlockRequirementLocalizationKey` | `str` |  |

### `CampaignCinematic`

Held by [`CampaignNodeEncounter`](#campaignnodeencounter).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `environment` | `environment` | [`Environment`](#environment) or `None` |  |
| `subsequent_viewing_environment` | `subsequentViewingEnvironment` | [`Environment`](#environment) or `None` |  |
| `trigger` | `trigger` | [`CinematicTrigger`](#cinematictrigger) or `None` |  |

### `CampaignElementIdentifier`

Held by [`ColiseumBossDefinition`](#coliseumbossdefinition), [`GameEvent`](#gameevent), [`GameEventInstance`](#gameeventinstance), [`GuildRaid`](#guildraid), [`GuildRaidLaunchConfig`](#guildraidlaunchconfig), [`GuildRaidPointsSummary`](#guildraidpointssummary), [`GuildRaidProgress`](#guildraidprogress), [`GuildRaidResult`](#guildraidresult) and 6 more.

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `campaign_id` | `campaignId` | `str` |  |
| `campaign_map_id` | `campaignMapId` | `str` |  |
| `campaign_mission_id` | `campaignMissionId` | `str` |  |
| `campaign_node_difficulty` | `campaignNodeDifficulty` | `int` | enum `CampaignNodeDifficulty` |
| `campaign_node_id` | `campaignNodeId` | `str` |  |

### `CampaignMap`

Held by [`Campaign`](#campaign).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `campaign_node_difficulty_group` | `campaignNodeDifficultyGroup` | `list` of [`CampaignNodeDifficultyGroup`](#campaignnodedifficultygroup) |  |
| `daily_battle_cap_key` | `dailyBattleCapKey` | `str` |  |
| `entry_category_allowed` | `entryCategoryAllowed` | [`EntryCategoryAllowed`](#entrycategoryallowed) or `None` |  |
| `entry_ownership_requirement` | `entryOwnershipRequirement` | `list` of [`BucketItem`](#bucketitem) |  |
| `game_mode_key` | `gameModeKey` | `str` |  |
| `grind_enabled` | `grindEnabled` | `bool` |  |
| `id` | `id` | `str` |  |
| `is_player_squad_supplied` | `isPlayerSquadSupplied` | `bool` |  |
| `progress` | `progress` | `int` | enum `CampaignElementProgress` |
| `unlock_requirement_localization_key` | `unlockRequirementLocalizationKey` | `str` |  |

### `CampaignMissionEnemyPreview`

Held by [`CampaignNodeMission`](#campaignnodemission), [`ConquestNode`](#conquestnode).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `base_enemy_item` | `baseEnemyItem` | [`BucketItem`](#bucketitem) or `None` |  |
| `displayed_enemy` | `displayedEnemy` | `bool` |  |
| `enemy_force_alignment` | `enemyForceAlignment` | `int` | enum `ForceAlignment` |
| `enemy_level` | `enemyLevel` | `int` |  |
| `enemy_relic_tier` | `enemyRelicTier` | `int` | enum `RelicTier` |
| `enemy_tier` | `enemyTier` | `int` | enum `UnitTier` |
| `era_level` | `eraLevel` | `int` |  |
| `era_thumbnail_name` | `eraThumbnailName` | `str` |  |
| `is_galactic_legend` | `isGalacticLegend` | `bool` |  |
| `is_ultimate_unlocked` | `isUltimateUnlocked` | `bool` |  |
| `omicron_count` | `omicronCount` | `int` |  |
| `prefab_name` | `prefabName` | `str` |  |
| `threat_level` | `threatLevel` | `int` | enum `ThreatLevel` |
| `thumbnail_name` | `thumbnailName` | `str` |  |
| `unit_class` | `unitClass` | `int` | enum `UnitClass` |
| `zeta_count` | `zetaCount` | `int` |  |

### `CampaignNode`

Held by [`CampaignNodeDifficultyGroup`](#campaignnodedifficultygroup).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `campaign_node_mission` | `campaignNodeMission` | `list` of [`CampaignNodeMission`](#campaignnodemission) |  |
| `combat_type` | `combatType` | `int` | enum `CombatType` |
| `cooldown_conditional_override_key` | `cooldownConditionalOverrideKey` | `str` |  |
| `cooldown_key` | `cooldownKey` | `str` |  |
| `daily_battle_cap_key` | `dailyBattleCapKey` | `str` |  |
| `dominant_class` | `dominantClass` | `int` | enum `UnitClass` |
| `entry_category_allowed` | `entryCategoryAllowed` | [`EntryCategoryAllowed`](#entrycategoryallowed) or `None` |  |
| `first_time_finish_cost` | `firstTimeFinishCost` | `list` of [`BucketItem`](#bucketitem) |  |
| `force_alignment` | `forceAlignment` | `int` | enum `ForceAlignment` |
| `grind_enabled` | `grindEnabled` | `bool` |  |
| `home_prefab` | `homePrefab` | `str` |  |
| `id` | `id` | `str` |  |
| `is_cannon` | `isCannon` | `bool` |  |
| `name_key` | `nameKey` | `str` |  |
| `progress` | `progress` | `int` | enum `CampaignElementProgress` |
| `unlock_requirement_localization_key` | `unlockRequirementLocalizationKey` | `str` |  |

### `CampaignNodeDifficultyGroup`

Held by [`CampaignMap`](#campaignmap).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `campaign_node` | `campaignNode` | `list` of [`CampaignNode`](#campaignnode) |  |
| `campaign_node_difficulty` | `campaignNodeDifficulty` | `int` | enum `CampaignNodeDifficulty` |
| `daily_battle_cap_key` | `dailyBattleCapKey` | `str` |  |
| `entry_category_allowed` | `entryCategoryAllowed` | [`EntryCategoryAllowed`](#entrycategoryallowed) or `None` |  |
| `grind_enabled` | `grindEnabled` | `bool` |  |
| `progress` | `progress` | `int` | enum `CampaignElementProgress` |
| `unlock_requirement_localization_key` | `unlockRequirementLocalizationKey` | `str` |  |

### `CampaignNodeEncounter`

Held by [`BattleDetails`](#battledetails), [`CampaignNodeMission`](#campaignnodemission).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `allow_chance_mechanics` | `allowChanceMechanics` | `bool` |  |
| `audio_key` | `audioKey` | `str` |  |
| `audio_victory_key` | `audioVictoryKey` | `str` |  |
| `detail_desc_key` | `detailDescKey` | `str` |  |
| `displayable_enemy_id` | `displayableEnemyId` | `list` of `str` |  |
| `displayable_granted_ability` | `displayableGrantedAbility` | `list` of `str` |  |
| `encounter_cinematics` | `encounterCinematics` | `list` of [`CampaignCinematic`](#campaigncinematic) |  |
| `encounter_desc_key` | `encounterDescKey` | `str` |  |
| `encounter_duration_limit` | `encounterDurationLimit` | `str` | int64 |
| `encounter_icon` | `encounterIcon` | `str` |  |
| `encounter_icon_position` | `encounterIconPosition` | `int` |  |
| `encounter_id` | `encounterId` | `str` |  |
| `encounter_message` | `encounterMessage` | `list` of [`ContextualMessageGroup`](#contextualmessagegroup) |  |
| `environment` | `environment` | `list` of [`Environment`](#environment) |  |
| `environment_collection_id` | `environmentCollectionId` | `str` |  |
| `first_time_encounter_message` | `firstTimeEncounterMessage` | `list` of [`ContextualMessageGroup`](#contextualmessagegroup) |  |
| `max_deployed_squad_size` | `maxDeployedSquadSize` | `int` |  |
| `points_to_complete` | `pointsToComplete` | `str` | int64 |
| `raid_progress_color` | `raidProgressColor` | `int` | enum `ColorType` |
| `score_to_complete` | `scoreToComplete` | `str` | int64 |

### `CampaignNodeMission`

Held by [`CampaignNode`](#campaignnode).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `activate_cost` | `activateCost` | `list` of [`BucketItem`](#bucketitem) |  |
| `audio_key` | `audioKey` | `str` |  |
| `auto_battle_enabled` | `autoBattleEnabled` | `bool` |  |
| `battle_duration_limit` | `battleDurationLimit` | `str` | int64 |
| `battle_speed_adjustable` | `battleSpeedAdjustable` | `bool` |  |
| `battle_support_allowed` | `battleSupportAllowed` | `bool` |  |
| `campaign_node_encounter` | `campaignNodeEncounter` | `list` of [`CampaignNodeEncounter`](#campaignnodeencounter) |  |
| `coliseum_point_source` | `coliseumPointSource` | `list` of `str` |  |
| `combat_type` | `combatType` | `int` | enum `CombatType` |
| `conditional_entry_cost_override` | `conditionalEntryCostOverride` | [`ConditionalBucket`](#conditionalbucket) or `None` |  |
| `conditional_rewards_preview` | `conditionalRewardsPreview` | `list` of [`ConditionalBucket`](#conditionalbucket) |  |
| `cooldown_conditional_override_key` | `cooldownConditionalOverrideKey` | `str` |  |
| `cooldown_key` | `cooldownKey` | `str` |  |
| `daily_battle_cap_key` | `dailyBattleCapKey` | `str` |  |
| `desc_key` | `descKey` | `str` |  |
| `detail_desc_key` | `detailDescKey` | `str` |  |
| `detail_image` | `detailImage` | `str` |  |
| `dynamic_description` | `dynamicDescription` | `list` of [`DynamicDescription`](#dynamicdescription) |  |
| `enemy_preview` | `enemyPreview` | `list` of [`BucketItem`](#bucketitem) |  |
| `enemy_unit_preview` | `enemyUnitPreview` | `list` of [`CampaignMissionEnemyPreview`](#campaignmissionenemypreview) |  |
| `entry_category_allowed` | `entryCategoryAllowed` | [`EntryCategoryAllowed`](#entrycategoryallowed) or `None` |  |
| `entry_cost_requirement` | `entryCostRequirement` | `list` of [`BucketItem`](#bucketitem) |  |
| `featured` | `featured` | `bool` |  |
| `first_complete_reward_preview` | `firstCompleteRewardPreview` | `list` of [`BucketItem`](#bucketitem) |  |
| `forced_player_squad` | `forcedPlayerSquad` | [`ForcedPlayerSquad`](#forcedplayersquad) or `None` |  |
| `granted_abilities` | `grantedAbilities` | `list` of [`MissionGrantedAbility`](#missiongrantedability) |  |
| `grind_enabled` | `grindEnabled` | `bool` |  |
| `group_image` | `groupImage` | `str` |  |
| `group_name_key` | `groupNameKey` | `str` |  |
| `has_forced_ally` | `hasForcedAlly` | `bool` |  |
| `holonode_planet_prefab_name` | `holonodePlanetPrefabName` | `str` |  |
| `id` | `id` | `str` |  |
| `immediate_regular_rank_reward_preview` | `immediateRegularRankRewardPreview` | `list` of [`RankRewardPreview`](#rankrewardpreview) |  |
| `instance_first_complete_reward_preview` | `instanceFirstCompleteRewardPreview` | `list` of [`BucketItem`](#bucketitem) |  |
| `max_points_per_attempt` | `maxPointsPerAttempt` | `int` |  |
| `name_key` | `nameKey` | `str` |  |
| `node_display_item` | `nodeDisplayItem` | `int` | enum `ItemType` |
| `overview_loc_key` | `overviewLocKey` | `str` |  |
| `player_ability_ref` | `playerAbilityRef` | `list` of [`AbilityReference`](#abilityreference) |  |
| `position` | `position` | [`Position`](#position) or `None` |  |
| `prefab` | `prefab` | `str` |  |
| `progress` | `progress` | `int` | enum `CampaignElementProgress` |
| `pve_datacron_allowed` | `pveDatacronAllowed` | `bool` |  |
| `raid_config_id` | `raidConfigId` | `str` |  |
| `raid_points_structure` | `raidPointsStructure` | [`RaidPointsStructure`](#raidpointsstructure) or `None` |  |
| `rank_reward_preview` | `rankRewardPreview` | `list` of [`RankRewardPreview`](#rankrewardpreview) |  |
| `recommendation_key` | `recommendationKey` | `str` |  |
| `recommended_era_level` | `recommendedEraLevel` | `int` |  |
| `recommended_gp` | `recommendedGp` | `int` |  |
| `recommended_unit_gp` | `recommendedUnitGp` | `int` |  |
| `requirement_override_key` | `requirementOverrideKey` | `str` |  |
| `retreat_enabled` | `retreatEnabled` | `bool` |  |
| `reward_preview` | `rewardPreview` | `list` of [`BucketItem`](#bucketitem) |  |
| `short_name_key` | `shortNameKey` | `str` |  |
| `simmable_override_enabled` | `simmableOverrideEnabled` | `bool` |  |
| `unit_replacement` | `unitReplacement` | `list` of [`UnitReplacement`](#unitreplacement) |  |
| `unlock_requirement_id` | `unlockRequirementId` | `str` |  |
| `unlock_requirement_localization_key` | `unlockRequirementLocalizationKey` | `str` |  |
| `visibility_requirement_id` | `visibilityRequirementId` | `str` |  |
| `volatile_access` | `volatileAccess` | `bool` |  |

### `CantinaCharacterDialog`

Held by [`ContextualMessage`](#contextualmessage).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `texture` | `texture` | `str` |  |

### `Category`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `desc_key` | `descKey` | `str` |  |
| `id` | `id` | `str` |  |
| `ui_filter` | `uiFilter` | `list` of `int` | enum `CombatType` |
| `visible` | `visible` | `bool` |  |

### `Challenge`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `action_link_def` | `actionLinkDef` | [`ActionLink`](#actionlink) or `None` |  |
| `claim_disabled` | `claimDisabled` | `bool` |  |
| `claim_disabled_message_key` | `claimDisabledMessageKey` | `str` |  |
| `claim_requirement` | `claimRequirement` | [`Requirement`](#requirement) or `None` |  |
| `claim_type` | `claimType` | `int` | enum `ChallengeClaimType` |
| `desc_key` | `descKey` | `str` |  |
| `desc_parameter_key` | `descParameterKey` | `list` of `str` |  |
| `details_key` | `detailsKey` | `str` |  |
| `hidden_in_main_quests` | `hiddenInMainQuests` | `bool` |  |
| `id` | `id` | `str` |  |
| `message_group` | `messageGroup` | [`ContextualMessageGroup`](#contextualmessagegroup) or `None` |  |
| `name_key` | `nameKey` | `str` |  |
| `next_challenge_id` | `nextChallengeId` | `str` |  |
| `platform_achievement_id` | `platformAchievementId` | `str` |  |
| `priority` | `priority` | `int` |  |
| `reward` | `reward` | `list` of [`BucketItem`](#bucketitem) |  |
| `reward_desc_key` | `rewardDescKey` | `str` |  |
| `reward_dialog_key` | `rewardDialogKey` | `str` |  |
| `reward_points` | `rewardPoints` | `int` |  |
| `reward_popup_enabled` | `rewardPopupEnabled` | `bool` |  |
| `reward_ratio` | `rewardRatio` | `float` |  |
| `reward_redirect_to_home` | `rewardRedirectToHome` | `bool` |  |
| `reward_type` | `rewardType` | `int` | enum `ChallengeRewardType` |
| `starter_guild_graduation` | `starterGuildGraduation` | `bool` |  |
| `style_id` | `styleId` | `str` |  |
| `task` | `task` | `list` of [`ChallengeTask`](#challengetask) |  |
| `type` | `type` | `int` | enum `ChallengeType` |
| `view_requirement` | `viewRequirement` | [`Requirement`](#requirement) or `None` |  |

### `ChallengeStyle`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `audio_key` | `audioKey` | `str` |  |
| `button_icon` | `buttonIcon` | `str` |  |
| `character_icon` | `characterIcon` | `str` |  |
| `character_name_key` | `characterNameKey` | `str` |  |
| `character_reward_icon` | `characterRewardIcon` | `str` |  |
| `complete_key` | `completeKey` | `str` |  |
| `id` | `id` | `str` |  |
| `quest_title_key` | `questTitleKey` | `str` |  |

### `ChallengeTask`

Held by [`Challenge`](#challenge).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `action_link_def` | `actionLinkDef` | [`ActionLink`](#actionlink) or `None` |  |
| `desc_key` | `descKey` | `str` |  |
| `hide_toast` | `hideToast` | `bool` |  |
| `id` | `id` | `str` |  |
| `name_key` | `nameKey` | `str` |  |

### `CharacterDialog`

Held by [`ContextualMessage`](#contextualmessage).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `animations` | `animations` | `list` of `str` |  |
| `audio_key` | `audioKey` | `str` |  |
| `character_prefab` | `characterPrefab` | `str` |  |
| `layout` | `layout` | `str` |  |
| `use_hologram_effect` | `useHologramEffect` | `bool` |  |

### `CharacterQuestLine`

Held by [`EpisodeDefinition`](#episodedefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `character_quest_block` | `characterQuestBlock` | `list` of [`QuestBlockDefinition`](#questblockdefinition) |  |
| `end_time` | `endTime` | `str` | int64 |
| `image` | `image` | `str` |  |
| `start_time` | `startTime` | `str` | int64 |
| `title_key` | `titleKey` | `str` |  |
| `unit_id` | `unitId` | `str` |  |

### `CinematicTrigger`

Held by [`CampaignCinematic`](#campaigncinematic).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `trigger_condition` | `triggerCondition` | `str` |  |

### `ClientCacheEntry`

Held by [`GameMetadata`](#gamemetadata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `domain` | `domain` | `int` | enum `ClientCacheDomain` |
| `version` | `version` | `int` |  |

### `ClientQualityData`

Held by [`GameMetadata`](#gamemetadata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `flag` | `flag` | `list` of `str` |  |
| `gc_activity_level` | `gcActivityLevel` | `int` | enum `GcActivityLevel` |
| `memory_level` | `memoryLevel` | `int` | enum `MemoryLevel` |
| `performance_level` | `performanceLevel` | `int` | enum `PerformanceLevel` |
| `vfx_allocation_level` | `vfxAllocationLevel` | `int` | enum `VfxAllocationLevel` |

### `ColiseumBossDefinition`

Held by [`ColiseumDefinition`](#coliseumdefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `boss_highlight_text` | `bossHighlightText` | `str` |  |
| `boss_reward_table` | `bossRewardTable` | `list` of [`ColiseumBossRewardTableDefinition`](#coliseumbossrewardtabledefinition) |  |
| `cantina_prefab` | `cantinaPrefab` | `str` |  |
| `environment_prefab` | `environmentPrefab` | `str` |  |
| `identifier` | `identifier` | [`CampaignElementIdentifier`](#campaignelementidentifier) or `None` |  |
| `long_intro_cinematic` | `longIntroCinematic` | `str` |  |
| `medium_intro_cinematic` | `mediumIntroCinematic` | `str` |  |
| `short_intro_cinematic` | `shortIntroCinematic` | `str` |  |
| `squad_type` | `squadType` | `int` | enum `SquadType` |
| `unit_prefab` | `unitPrefab` | `str` |  |

### `ColiseumBossRewardTableDefinition`

Held by [`ColiseumBossDefinition`](#coliseumbossdefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `boss_progression_reward_preview` | `bossProgressionRewardPreview` | `list` of [`RankRewardPreview`](#rankrewardpreview) |  |
| `boss_progression_reward_table_id` | `bossProgressionRewardTableId` | `str` |  |
| `mission_id` | `missionId` | `str` |  |

### `ColiseumBossSchedule`

Held by [`ColiseumDefinition`](#coliseumdefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `boss_index` | `bossIndex` | `int` |  |
| `end_time` | `endTime` | `str` | int64 |
| `era_day_index` | `eraDayIndex` | `int` |  |
| `review_time` | `reviewTime` | `str` | int64 |
| `start_time` | `startTime` | `str` | int64 |

### `ColiseumDefinition`

Held by [`EraDefinition`](#eradefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `boss_definition` | `bossDefinition` | `list` of [`ColiseumBossDefinition`](#coliseumbossdefinition) |  |
| `boss_schedule` | `bossSchedule` | `list` of [`ColiseumBossSchedule`](#coliseumbossschedule) |  |
| `daily_rank_reward_preview` | `dailyRankRewardPreview` | `list` of [`RankRewardPreview`](#rankrewardpreview) |  |
| `daily_rank_reward_table_id` | `dailyRankRewardTableId` | `str` |  |

### `ConditionalBucket`

Held by [`CampaignNodeMission`](#campaignnodemission), [`ConquestMission`](#conquestmission).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `bucket_item` | `bucketItem` | `list` of [`BucketItem`](#bucketitem) |  |
| `requirement_id` | `requirementId` | `str` |  |

### `ConfigEntry`

Held by [`GameMetadata`](#gamemetadata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `key` | `key` | `str` |  |
| `value` | `value` | `str` |  |

### `ConquestDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `chase_character_texture` | `chaseCharacterTexture` | `str` |  |
| `conquest_difficulty` | `conquestDifficulty` | `list` of [`ConquestDifficulty`](#conquestdifficulty) |  |
| `conquest_pass_popup_background` | `conquestPassPopupBackground` | `str` |  |
| `conquest_pass_popup_character` | `conquestPassPopupCharacter` | `str` |  |
| `consumable_detail` | `consumableDetail` | `list` of [`ConsumableDetails`](#consumabledetails) |  |
| `description_key` | `descriptionKey` | `str` |  |
| `id` | `id` | `str` |  |
| `misc_entry` | `miscEntry` | `list` of [`ConquestPurchasePassMiscTextEntry`](#conquestpurchasepassmisctextentry) |  |
| `name_key` | `nameKey` | `str` |  |
| `stamina_stat_allowlist` | `staminaStatAllowlist` | `str` |  |
| `visibility` | `visibility` | `list` of [`ConquestVisibility`](#conquestvisibility) |  |

### `ConquestDifficulty`

Held by [`ConquestDefinition`](#conquestdefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `int` | enum `CampaignNodeDifficulty` |
| `immediate_rank_reward_preview` | `immediateRankRewardPreview` | `list` of [`RankRewardPreview`](#rankrewardpreview) |  |
| `min_gp` | `minGp` | `int` |  |
| `name_key` | `nameKey` | `str` |  |
| `premium_immediate_rank_reward_preview` | `premiumImmediateRankRewardPreview` | `list` of [`RankRewardPreview`](#rankrewardpreview) |  |
| `rank_reward_preview` | `rankRewardPreview` | `list` of [`RankRewardPreview`](#rankrewardpreview) |  |
| `recommended_min_gp` | `recommendedMinGp` | `int` |  |
| `sector` | `sector` | `list` of [`ConquestSector`](#conquestsector) |  |

### `ConquestMission`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `battle_details` | `battleDetails` | [`BattleDetails`](#battledetails) or `None` |  |
| `conditional_rewards_preview` | `conditionalRewardsPreview` | `list` of [`ConditionalBucket`](#conditionalbucket) |  |
| `entry_cost_requirement` | `entryCostRequirement` | `list` of [`BucketItem`](#bucketitem) |  |
| `id` | `id` | `str` |  |
| `instance_first_complete_reward_preview` | `instanceFirstCompleteRewardPreview` | `list` of [`BucketItem`](#bucketitem) |  |
| `recommendation_key` | `recommendationKey` | `str` |  |
| `reward_preview` | `rewardPreview` | `list` of [`BucketItem`](#bucketitem) |  |

### `ConquestNode`

Held by [`ConquestSector`](#conquestsector).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `conquest_completion_node` | `conquestCompletionNode` | `bool` |  |
| `conquest_mission_id` | `conquestMissionId` | `str` |  |
| `enemy_unit_preview` | `enemyUnitPreview` | `list` of [`CampaignMissionEnemyPreview`](#campaignmissionenemypreview) |  |
| `finish_sector` | `finishSector` | `bool` |  |
| `id` | `id` | `str` |  |
| `name_key` | `nameKey` | `str` |  |
| `style` | `style` | `int` | enum `ConquestNodeStyle` |
| `type` | `type` | `int` | enum `ConquestNodeType` |
| `unlock_requirement_id` | `unlockRequirementId` | `str` |  |

### `ConquestPurchasePassMiscTextEntry`

Held by [`ConquestDefinition`](#conquestdefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `sprite_name` | `spriteName` | `str` |  |
| `text_id` | `textId` | `str` |  |
| `type` | `type` | `int` | enum `ConquestPurchasePassMiscTextEntryType` |

### `ConquestSector`

Held by [`ConquestDifficulty`](#conquestdifficulty).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `art_tile` | `artTile` | `str` |  |
| `background_prefab_name` | `backgroundPrefabName` | `str` |  |
| `environment_title_key` | `environmentTitleKey` | `str` |  |
| `id` | `id` | `str` |  |
| `node` | `node` | `list` of [`ConquestNode`](#conquestnode) |  |
| `prefab_name` | `prefabName` | `str` |  |
| `title_key` | `titleKey` | `str` |  |

### `ConquestVisibility`

Held by [`ConquestDefinition`](#conquestdefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `distance` | `distance` | `int` |  |
| `type` | `type` | `int` | enum `ConquestNodeType` |

### `ConsumableDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `active_time_in_seconds` | `activeTimeInSeconds` | `str` | int64 |
| `consumable_type_id` | `consumableTypeId` | `str` |  |
| `description_key` | `descriptionKey` | `str` |  |
| `effect_icon_key` | `effectIconKey` | `str` |  |
| `energy_regen_time_reduction` | `energyRegenTimeReduction` | `int` |  |
| `granted_ability` | `grantedAbility` | `list` of [`MissionGrantedAbility`](#missiongrantedability) |  |
| `icon_key` | `iconKey` | `str` |  |
| `id` | `id` | `str` |  |
| `name_key` | `nameKey` | `str` |  |
| `stamina_recovery` | `staminaRecovery` | `int` |  |
| `stamina_regen_time_reduction` | `staminaRegenTimeReduction` | `int` |  |
| `targeted_stat` | `targetedStat` | `list` of [`TargetedStat`](#targetedstat) |  |
| `tier_id` | `tierId` | `str` |  |
| `total_battle_use` | `totalBattleUse` | `int` |  |

### `ConsumableDetails`

Held by [`ConquestDefinition`](#conquestdefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `max_count` | `maxCount` | `int` |  |
| `type_id` | `typeId` | `str` |  |

### `ConsumableTierDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `effect_icon_frame_key` | `effectIconFrameKey` | `str` |  |
| `icon_key` | `iconKey` | `str` |  |
| `id` | `id` | `str` |  |
| `name_key` | `nameKey` | `str` |  |
| `rarity` | `rarity` | `int` | enum `Rarity` |

### `ConsumableType`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `description_key` | `descriptionKey` | `str` |  |
| `icon_key` | `iconKey` | `str` |  |
| `name_key` | `nameKey` | `str` |  |
| `type_id` | `typeId` | `str` |  |

### `ContentSegment`

Held by [`SegmentedContent`](#segmentedcontent).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `files` | `files` | `list` of [`ContentSegmentFile`](#contentsegmentfile) |  |
| `name` | `name` | `str` |  |

### `ContentSegmentFile`

Held by [`ContentSegment`](#contentsegment).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `filters` | `filters` | `str` |  |
| `group_id` | `groupId` | `str` |  |
| `id` | `id` | `str` |  |
| `path` | `path` | `str` |  |
| `size` | `size` | `int` |  |

### `ContextualMessage`

Held by [`ContextualMessageGroup`](#contextualmessagegroup).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `action_link` | `actionLink` | `str` |  |
| `action_link_def` | `actionLinkDef` | [`ActionLink`](#actionlink) or `None` |  |
| `appear_event` | `appearEvent` | `list` of `str` |  |
| `can_dismiss_while_hidden` | `canDismissWhileHidden` | `bool` |  |
| `cantina_character_dialog` | `cantinaCharacterDialog` | [`CantinaCharacterDialog`](#cantinacharacterdialog) or `None` |  |
| `character_dialog` | `characterDialog` | [`CharacterDialog`](#characterdialog) or `None` |  |
| `client_requirement` | `clientRequirement` | [`Requirement`](#requirement) or `None` |  |
| `dismiss_event` | `dismissEvent` | `list` of `str` |  |
| `ftue_sub_step` | `ftueSubStep` | `int` |  |
| `hide_event` | `hideEvent` | `list` of `str` |  |
| `id` | `id` | `str` |  |
| `message_context_data` | `messageContextData` | [`MessageContextData`](#messagecontextdata) or `None` |  |
| `next_message_id` | `nextMessageId` | `str` |  |
| `next_message_id_decline` | `nextMessageIdDecline` | `str` |  |
| `point_at` | `pointAt` | [`PointAtElement`](#pointatelement) or `None` |  |
| `show_exit_button` | `showExitButton` | `bool` |  |
| `store_promo_dialog` | `storePromoDialog` | [`StorePromoDialog`](#storepromodialog) or `None` |  |
| `text_key` | `textKey` | `str` |  |
| `title_key` | `titleKey` | `str` |  |
| `type` | `type` | `int` | enum `ContextualMessageType` |

### `ContextualMessageGroup`

Held by [`CampaignNodeEncounter`](#campaignnodeencounter), [`Challenge`](#challenge), [`GameEvent`](#gameevent).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `can_dismiss_while_hidden` | `canDismissWhileHidden` | `bool` |  |
| `end_time` | `endTime` | `str` | int64 |
| `group_id` | `groupId` | `str` |  |
| `is_ftue` | `isFtue` | `bool` |  |
| `message` | `message` | `list` of [`ContextualMessage`](#contextualmessage) |  |
| `priority` | `priority` | `int` |  |
| `start_message` | `startMessage` | `str` |  |
| `start_time` | `startTime` | `str` | int64 |

### `ContextualStoreItem`

Held by [`LinkedStoreItem`](#linkedstoreitem).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `store_item_id` | `storeItemId` | `list` of `str` |  |

### `ConversionItem`

Held by [`ConversionItemPrioritized`](#conversionitemprioritized), [`ConversionSet`](#conversionset).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `point_value` | `pointValue` | `int` |  |
| `type` | `type` | `int` | enum `ItemType` |

### `ConversionItemPrioritized`

Held by [`ConversionSet`](#conversionset).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `item` | `item` | [`ConversionItem`](#conversionitem) or `None` |  |
| `priority` | `priority` | `int` |  |

### `ConversionSet`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `consumable` | `consumable` | `list` of [`ConversionItem`](#conversionitem) |  |
| `output` | `output` | [`ConversionItemPrioritized`](#conversionitemprioritized) or `None` |  |
| `surplus` | `surplus` | [`ConversionItem`](#conversionitem) or `None` |  |

### `Cooldown`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `refresh_cost` | `refreshCost` | [`BucketItem`](#bucketitem) or `None` |  |

### `CraftingMaterialDef`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `action_link_lookup` | `actionLinkLookup` | `list` of [`LookupActionLink`](#lookupactionlink) |  |
| `desc_key` | `descKey` | `str` |  |
| `icon_key` | `iconKey` | `str` |  |
| `id` | `id` | `str` |  |
| `lookup_mission` | `lookupMission` | `list` of [`LookupMission`](#lookupmission) |  |
| `name_key` | `nameKey` | `str` |  |
| `obtainable_time` | `obtainableTime` | `str` | int64 |
| `raid_immediate_lookup` | `raidImmediateLookup` | `list` of [`LookupMission`](#lookupmission) |  |
| `raid_lookup` | `raidLookup` | `list` of [`LookupMission`](#lookupmission) |  |
| `rarity` | `rarity` | `int` | enum `Rarity` |
| `recipe_id` | `recipeId` | `str` |  |
| `sell_value` | `sellValue` | [`CurrencyItem`](#currencyitem) or `None` |  |
| `tier` | `tier` | `int` | enum `UnitTier` |
| `training_cost` | `trainingCost` | `int` |  |
| `training_cost_max_level` | `trainingCostMaxLevel` | `int` |  |
| `type` | `type` | `int` | enum `MaterialType` |
| `unit_def_reference` | `unitDefReference` | `str` |  |
| `xp_value` | `xpValue` | `int` |  |

### `CrewMember`

Held by [`UnitDef`](#unitdef).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `skill_reference` | `skillReference` | `list` of [`SkillDefinitionReference`](#skilldefinitionreference) |  |
| `skillless_crew_ability_id` | `skilllessCrewAbilityId` | `str` |  |
| `slot` | `slot` | `int` |  |
| `unit_id` | `unitId` | `str` |  |

### `CurrencyItem`

Held by [`CraftingMaterialDef`](#craftingmaterialdef), [`EquipmentDef`](#equipmentdef), [`GuildInventory`](#guildinventory), [`StatMod`](#statmod).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `bonus_quantity` | `bonusQuantity` | `int` |  |
| `currency` | `currency` | `int` | enum `CurrencyType` |
| `quantity` | `quantity` | `str` | int64 |

### `DailyActionCap`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `max_actions` | `maxActions` | `int` |  |
| `purchase_cost` | `purchaseCost` | `list` of [`BucketItem`](#bucketitem) |  |
| `unlimited_purchases` | `unlimitedPurchases` | `bool` |  |

### `DailyLoginRewardDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `catch_up` | `catchUp` | `int` | enum `CalendarCatchUp` |
| `catchup_cost` | `catchupCost` | [`BucketItem`](#bucketitem) or `None` |  |
| `category` | `category` | `str` |  |
| `completion_behavior` | `completionBehavior` | `int` | enum `CalendarCompletionBehavior` |
| `default_bucket_item` | `defaultBucketItem` | [`BucketItem`](#bucketitem) or `None` |  |
| `delay_first_reward` | `delayFirstReward` | `bool` |  |
| `expiry` | `expiry` | [`CalendarExpiry`](#calendarexpiry) or `None` |  |
| `icon` | `icon` | `str` |  |
| `id` | `id` | `str` |  |
| `message` | `message` | `str` |  |
| `missed_consequence` | `missedConsequence` | `int` | enum `CalendarMissedConsequence` |
| `monthly` | `monthly` | `bool` |  |
| `reset_time_offset` | `resetTimeOffset` | `str` | int64 |
| `reward` | `reward` | `list` of [`BucketItem`](#bucketitem) |  |
| `title` | `title` | `str` |  |
| `use_server_reset_time` | `useServerResetTime` | `bool` |  |
| `visual_override` | `visualOverride` | [`CalendarVisuals`](#calendarvisuals) or `None` |  |

### `Datacron`

Held by [`PlayerProfile`](#playerprofile).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `affix` | `affix` | `list` of [`DatacronAffix`](#datacronaffix) |  |
| `focused` | `focused` | `bool` |  |
| `id` | `id` | `str` |  |
| `locked` | `locked` | `bool` |  |
| `reroll_count` | `rerollCount` | `int` |  |
| `reroll_index` | `rerollIndex` | `int` |  |
| `reroll_option` | `rerollOption` | `list` of [`DatacronAffix`](#datacronaffix) |  |
| `set_id` | `setId` | `int` |  |
| `tag` | `tag` | `list` of `str` |  |
| `template_id` | `templateId` | `str` |  |

### `DatacronAffix`

Held by [`Datacron`](#datacron), [`DatacronBattleStat`](#datacronbattlestat).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `ability_id` | `abilityId` | `str` |  |
| `required_relic_tier` | `requiredRelicTier` | `int` | enum `RelicTier` |
| `required_unit_tier` | `requiredUnitTier` | `int` | enum `UnitTier` |
| `scope_icon` | `scopeIcon` | `str` |  |
| `stat_type` | `statType` | `int` | enum `UnitStat` |
| `stat_value` | `statValue` | `str` | int64 |
| `tag` | `tag` | `list` of `str` |  |
| `target_rule` | `targetRule` | `str` |  |

### `DatacronAffixTemplate`

Held by [`DatacronAffixTemplateSet`](#datacronaffixtemplateset).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `ability_id` | `abilityId` | `str` |  |
| `max_tier` | `maxTier` | `int` |  |
| `min_tier` | `minTier` | `int` |  |
| `scope_icon` | `scopeIcon` | `str` |  |
| `stat_type` | `statType` | `int` | enum `UnitStat` |
| `stat_value_max` | `statValueMax` | `str` | int64 |
| `stat_value_min` | `statValueMin` | `str` | int64 |
| `tag` | `tag` | `list` of `str` |  |
| `target_rule` | `targetRule` | `str` |  |

### `DatacronAffixTemplateSet`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `affix` | `affix` | `list` of [`DatacronAffixTemplate`](#datacronaffixtemplate) |  |
| `id` | `id` | `str` |  |

### `DatacronBattleStat`

Held by [`Squad`](#squad), [`TerritoryWarPlayerStatus`](#territorywarplayerstatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `affix` | `affix` | `list` of [`DatacronAffix`](#datacronaffix) |  |
| `highest_tier_applied` | `highestTierApplied` | `int` |  |
| `id` | `id` | `str` |  |
| `set_id` | `setId` | `int` |  |
| `tag` | `tag` | `list` of `str` |  |
| `template_id` | `templateId` | `str` |  |

### `DatacronHelpEntry`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `body` | `body` | `str` |  |
| `title` | `title` | `str` |  |

### `DatacronSet`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `detail_prefab` | `detailPrefab` | `str` |  |
| `display_name` | `displayName` | `str` |  |
| `expiration_time_ms` | `expirationTimeMs` | `str` | int64 |
| `focused_tier` | `focusedTier` | `list` of [`DatacronSetTier`](#datacronsettier) |  |
| `icon` | `icon` | `str` |  |
| `id` | `id` | `int` |  |
| `set_material` | `setMaterial` | `list` of [`DatacronSetMaterial`](#datacronsetmaterial) |  |
| `tier` | `tier` | `list` of [`DatacronSetTier`](#datacronsettier) |  |

### `DatacronSetMaterial`

Held by [`DatacronSet`](#datacronset).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `dust_grant_recipe_id` | `dustGrantRecipeId` | `str` |  |
| `material_id` | `materialId` | `str` |  |
| `quantity_per_dust_grant` | `quantityPerDustGrant` | `int` |  |

### `DatacronSetTier`

Held by [`DatacronSet`](#datacronset).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `dust_grant_recipe_id` | `dustGrantRecipeId` | `str` |  |
| `id` | `id` | `int` |  |
| `reroll_cost_recipe_id` | `rerollCostRecipeId` | `list` of `str` |  |
| `scope_identifier` | `scopeIdentifier` | `int` | enum `DatacronScopeIdentifier` |
| `upgrade_cost_recipe_id` | `upgradeCostRecipeId` | `str` |  |

### `DatacronTemplate`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `allow_reroll` | `allowReroll` | `bool` |  |
| `fixed_tag` | `fixedTag` | `list` of `str` |  |
| `focused` | `focused` | `bool` |  |
| `focused_icon` | `focusedIcon` | `str` |  |
| `focused_prefab` | `focusedPrefab` | `str` |  |
| `id` | `id` | `str` |  |
| `initial_tiers` | `initialTiers` | `int` |  |
| `max_rerolls` | `maxRerolls` | `int` |  |
| `reference_template_id` | `referenceTemplateId` | `str` |  |
| `set_id` | `setId` | `int` |  |
| `tier` | `tier` | `list` of [`DatacronTemplateTier`](#datacrontemplatetier) |  |

### `DatacronTemplateTier`

Held by [`DatacronTemplate`](#datacrontemplate).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `affix_template_set_id` | `affixTemplateSetId` | `list` of `str` |  |
| `id` | `id` | `int` |  |
| `initial_affix_template_set_ids` | `initialAffixTemplateSetIds` | `list` of `str` |  |
| `override_scope_identifier` | `overrideScopeIdentifier` | `int` | enum `DatacronScopeIdentifier` |
| `override_upgrade_cost_recipe_id` | `overrideUpgradeCostRecipeId` | `str` |  |
| `required_relic_tier` | `requiredRelicTier` | `int` | enum `RelicTier` |
| `required_unit_tier` | `requiredUnitTier` | `int` | enum `UnitTier` |

### `DynamicDescription`

Held by [`CampaignNodeMission`](#campaignnodemission), [`TerritoryBattleDefinition`](#territorybattledefinition), [`TerritoryTournamentDefinition`](#territorytournamentdefinition), [`TerritoryWarDefinition`](#territorywardefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `ability_description_key` | `abilityDescriptionKey` | `str` |  |
| `ability_name_key` | `abilityNameKey` | `str` |  |
| `ability_texture` | `abilityTexture` | `str` |  |
| `background_override_sprite` | `backgroundOverrideSprite` | `str` |  |
| `description_type` | `descriptionType` | `int` | enum `DynamicDescriptionType` |
| `header_key` | `headerKey` | `str` |  |
| `margin_left` | `marginLeft` | `int` |  |
| `text_alignment` | `textAlignment` | `int` | enum `DynamicDescriptionTextAlignmentType` |
| `text_column` | `textColumn` | `list` of [`DynamicDescriptionTextColumn`](#dynamicdescriptiontextcolumn) |  |
| `text_key` | `textKey` | `str` |  |
| `unit_name_key` | `unitNameKey` | `str` |  |
| `unit_texture` | `unitTexture` | `str` |  |

### `DynamicDescriptionTextColumn`

Held by [`DynamicDescription`](#dynamicdescription).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `body_alignment` | `bodyAlignment` | `int` | enum `DynamicDescriptionTextAlignmentType` |
| `body_key` | `bodyKey` | `str` |  |
| `header_key` | `headerKey` | `str` |  |
| `tag` | `tag` | `str` |  |

### `EADPParameters`

Held by [`GameMetadata`](#gamemetadata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `ea_mobile_client_id` | `eaMobileClientId` | `str` |  |
| `eadp_achievement_code` | `eadpAchievementCode` | `str` |  |
| `eadp_allowed_crypt_key` | `eadpAllowedCryptKey` | `str` |  |
| `eadp_base_url` | `eadpBaseUrl` | `str` |  |
| `eadp_base_url_client` | `eadpBaseUrlClient` | `str` |  |
| `eadp_client_id` | `eadpClientId` | `str` |  |
| `eadp_client_secret` | `eadpClientSecret` | `str` |  |
| `eadp_commerce_group_name` | `eadpCommerceGroupName` | `str` |  |
| `eadp_content_id` | `eadpContentId` | `str` |  |
| `eadp_encrypt_seed` | `eadpEncryptSeed` | `str` |  |
| `eadp_ens_api_key` | `eadpEnsApiKey` | `str` |  |
| `eadp_ens_api_secret` | `eadpEnsApiSecret` | `str` |  |
| `eadp_ens_game_id` | `eadpEnsGameId` | `str` |  |
| `eadp_env` | `eadpEnv` | `str` |  |
| `eadp_multiplayer_id` | `eadpMultiplayerId` | `str` |  |
| `eadp_product_id` | `eadpProductId` | `str` |  |
| `eadp_sell_id` | `eadpSellId` | `str` |  |
| `eadp_title` | `eadpTitle` | `str` |  |
| `eadp_title_id` | `eadpTitleId` | `str` |  |
| `eadp_um_client_id` | `eadpUmClientId` | `str` |  |
| `eadp_windows_achievement_code` | `eadpWindowsAchievementCode` | `str` |  |
| `eadp_windows_commerce_group_name` | `eadpWindowsCommerceGroupName` | `str` |  |
| `eadp_windows_content_id` | `eadpWindowsContentId` | `str` |  |
| `eadp_windows_encrypt_seed` | `eadpWindowsEncryptSeed` | `str` |  |
| `eadp_windows_multiplayer_id` | `eadpWindowsMultiplayerId` | `str` |  |
| `eadp_windows_title` | `eadpWindowsTitle` | `str` |  |

### `Effect`

Held by [`Effect`](#effect), [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `additive_amount_decimal` | `additiveAmountDecimal` | `str` | int64 |
| `apply_effect_enabled` | `applyEffectEnabled` | `bool` |  |
| `apply_effect_label` | `applyEffectLabel` | `str` |  |
| `apply_type` | `applyType` | `int` | enum `EffectApplyType` |
| `blackboard_compare_name` | `blackboardCompareName` | `str` |  |
| `blackboard_name` | `blackboardName` | `str` |  |
| `chance` | `chance` | `int` |  |
| `context_index` | `contextIndex` | `list` of `int` |  |
| `context_multiplier_decimal` | `contextMultiplierDecimal` | `int` |  |
| `damage_type` | `damageType` | `int` | enum `EffectDamageType` |
| `descriptive_tag` | `descriptiveTag` | `list` of [`EffectTag`](#effecttag) |  |
| `effect_definition` | `effectDefinition` | `list` of [`Effect`](#effect) |  |
| `effect_reference` | `effectReference` | `list` of [`EffectReference`](#effectreference) |  |
| `effected_tag` | `effectedTag` | `list` of [`EffectTag`](#effecttag) |  |
| `expiration_condition` | `expirationCondition` | `list` of [`BattleCondition`](#battlecondition) |  |
| `expire_on_application` | `expireOnApplication` | `bool` |  |
| `icon_color` | `iconColor` | `str` |  |
| `id` | `id` | `str` |  |
| `ignore_damage_animation` | `ignoreDamageAnimation` | `bool` |  |
| `infinite_cycle_effect` | `infiniteCycleEffect` | `list` of `str` |  |
| `max_bonus_moves` | `maxBonusMoves` | `int` |  |
| `multiplier_amount_decimal` | `multiplierAmountDecimal` | `int` |  |
| `param` | `param` | `list` of `str` |  |
| `persistent_icon` | `persistentIcon` | `str` |  |
| `persistent_icon_groupable` | `persistentIconGroupable` | `bool` |  |
| `persistent_icon_overlay` | `persistentIconOverlay` | `str` |  |
| `persistent_icon_priority` | `persistentIconPriority` | `int` |  |
| `persistent_loc_key` | `persistentLocKey` | `str` |  |
| `persistent_vfx_reference` | `persistentVfxReference` | [`PersistentVfxReference`](#persistentvfxreference) or `None` |  |
| `replace_table_id` | `replaceTableId` | `str` |  |
| `result_variance_decimal` | `resultVarianceDecimal` | `int` |  |
| `stacking_line_override` | `stackingLineOverride` | `str` |  |
| `summon_count` | `summonCount` | `int` |  |
| `summon_effect` | `summonEffect` | `list` of [`Effect`](#effect) |  |
| `summon_enable_initial_vfx` | `summonEnableInitialVfx` | `bool` |  |
| `summon_era_level` | `summonEraLevel` | `int` |  |
| `summon_id` | `summonId` | `str` |  |
| `summon_level` | `summonLevel` | `int` |  |
| `summon_marker_index` | `summonMarkerIndex` | `int` |  |
| `summon_rarity` | `summonRarity` | `int` | enum `Rarity` |
| `summon_squad_increase` | `summonSquadIncrease` | `int` |  |
| `summon_tier` | `summonTier` | `int` | enum `UnitTier` |
| `target` | `target` | `list` of [`EffectTarget`](#effecttarget) |  |
| `trigger_condition` | `triggerCondition` | `list` of [`BattleCondition`](#battlecondition) |  |
| `trigger_on_application` | `triggerOnApplication` | `bool` |  |
| `triggered_loc_key` | `triggeredLocKey` | `str` |  |
| `triggered_vfx` | `triggeredVfx` | `str` |  |
| `type` | `type` | `int` | enum `EffectType` |

### `EffectReference`

Held by [`Ability`](#ability), [`AbilityTier`](#abilitytier), [`Effect`](#effect).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `context_index` | `contextIndex` | `list` of `int` |  |
| `id` | `id` | `str` |  |
| `max_bonus_move` | `maxBonusMove` | `int` |  |

### `EffectTag`

Held by [`Ability`](#ability), [`AbilityTier`](#abilitytier), [`Effect`](#effect).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `exclude` | `exclude` | `bool` |  |
| `tag` | `tag` | `str` |  |

### `EffectTagCriteria`

Held by [`EffectTarget`](#effecttarget).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `exclude` | `exclude` | `bool` |  |
| `tag` | `tag` | `str` |  |

### `EffectTarget`

Held by [`Ability`](#ability), [`Effect`](#effect), [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `active_effect_tag_criteria` | `activeEffectTagCriteria` | `list` of [`EffectTagCriteria`](#effecttagcriteria) |  |
| `battle_deployment_state` | `battleDeploymentState` | `int` | enum `BattleDeploymentState` |
| `battle_side` | `battleSide` | `int` | enum `EffectTargetBattleSide` |
| `category` | `category` | [`EffectTargetCategoryCriteria`](#effecttargetcategorycriteria) or `None` |  |
| `exclude_selected_target` | `excludeSelectedTarget` | `bool` |  |
| `exclude_self` | `excludeSelf` | `bool` |  |
| `force_alignment` | `forceAlignment` | `list` of `int` | enum `ForceAlignment` |
| `health_state` | `healthState` | `int` | enum `UnitHealthState` |
| `id` | `id` | `str` |  |
| `required_active_effect_tag_criteria` | `requiredActiveEffectTagCriteria` | `list` of [`EffectTagCriteria`](#effecttagcriteria) |  |
| `required_category` | `requiredCategory` | [`EffectTargetCategoryCriteria`](#effecttargetcategorycriteria) or `None` |  |
| `stat_value` | `statValue` | `list` of [`StatValueRange`](#statvaluerange) |  |
| `unit_class` | `unitClass` | `list` of `int` | enum `UnitClass` |
| `unit_select` | `unitSelect` | `int` | enum `EffectTargetUnitSelect` |

### `EffectTargetCategory`

Held by [`EffectTargetCategoryCriteria`](#effecttargetcategorycriteria).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `category_id` | `categoryId` | `str` |  |
| `exclude` | `exclude` | `bool` |  |

### `EffectTargetCategoryCriteria`

Held by [`EffectTarget`](#effecttarget).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `category` | `category` | `list` of [`EffectTargetCategory`](#effecttargetcategory) |  |
| `category_id` | `categoryId` | `list` of `str` |  |
| `exclude` | `exclude` | `bool` |  |

### `EnergyRewardDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `claimable_desc_key` | `claimableDescKey` | `str` |  |
| `claimable_title_key` | `claimableTitleKey` | `str` |  |
| `energy_type` | `energyType` | `int` | enum `EnergyType` |
| `instance` | `instance` | `list` of [`EnergyRewardInstance`](#energyrewardinstance) |  |
| `show_requirement` | `showRequirement` | [`Requirement`](#requirement) or `None` |  |
| `upcoming_desc_key` | `upcomingDescKey` | `str` |  |
| `upcoming_title_key` | `upcomingTitleKey` | `str` |  |

### `EnergyRewardInstance`

Held by [`EnergyRewardDefinition`](#energyrewarddefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `amount` | `amount` | `int` |  |
| `duration` | `duration` | `int` |  |
| `start` | `start` | `int` |  |
| `type` | `type` | `int` | enum `EnergyRewardInstanceType` |

### `EntryCategoryAllowed`

Held by [`BattleDetails`](#battledetails), [`Campaign`](#campaign), [`CampaignMap`](#campaignmap), [`CampaignNode`](#campaignnode), [`CampaignNodeDifficultyGroup`](#campaignnodedifficultygroup), [`CampaignNodeMission`](#campaignnodemission), [`GameEventInstance`](#gameeventinstance), [`TerritoryTournamentDuelZoneDefinition`](#territorytournamentduelzonedefinition) and 2 more.

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `big_unit_limit` | `bigUnitLimit` | `int` |  |
| `category_id` | `categoryId` | `list` of `str` |  |
| `commander_category_id` | `commanderCategoryId` | `list` of `str` |  |
| `era_exclusive` | `eraExclusive` | `bool` |  |
| `exclude_category_id` | `excludeCategoryId` | `list` of `str` |  |
| `legend_limit` | `legendLimit` | `int` |  |
| `mandatory_datacron` | `mandatoryDatacron` | [`MandatoryDatacron`](#mandatorydatacron) or `None` |  |
| `mandatory_roster_unit` | `mandatoryRosterUnit` | `list` of [`MandatoryRosterUnit`](#mandatoryrosterunit) |  |
| `match_type` | `matchType` | `int` | enum `CategoryMatchType` |
| `maximum_allowed_unit_quantity` | `maximumAllowedUnitQuantity` | `int` |  |
| `maximum_reinforcement` | `maximumReinforcement` | `int` |  |
| `minimum_ability_level_all` | `minimumAbilityLevelAll` | `int` |  |
| `minimum_ability_level_avg` | `minimumAbilityLevelAvg` | `int` |  |
| `minimum_era_level` | `minimumEraLevel` | `int` |  |
| `minimum_galactic_power` | `minimumGalacticPower` | `int` |  |
| `minimum_mod_rarity` | `minimumModRarity` | `int` | enum `Rarity` |
| `minimum_owned_unit_quantity` | `minimumOwnedUnitQuantity` | `int` |  |
| `minimum_reinforcement` | `minimumReinforcement` | `int` |  |
| `minimum_relic_tier` | `minimumRelicTier` | `int` | enum `RelicTier` |
| `minimum_required_unit_quantity` | `minimumRequiredUnitQuantity` | `int` |  |
| `minimum_unit_level` | `minimumUnitLevel` | `int` |  |
| `minimum_unit_rarity` | `minimumUnitRarity` | `int` | enum `Rarity` |
| `minimum_unit_tier` | `minimumUnitTier` | `int` | enum `UnitTier` |
| `unit_guide_minimum_required_unit_quantity` | `unitGuideMinimumRequiredUnitQuantity` | `int` |  |

### `Environment`

Held by [`CampaignCinematic`](#campaigncinematic), [`CampaignNodeEncounter`](#campaignnodeencounter), [`EnvironmentCollection`](#environmentcollection), [`GameEvent`](#gameevent), [`TerritoryTournamentDuelZoneDefinition`](#territorytournamentduelzonedefinition), [`TerritoryWarConflictZoneDefinition`](#territorywarconflictzonedefinition), [`TerritoryWarDefinition`](#territorywardefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `layout` | `layout` | `str` |  |
| `layout_prefab` | `layoutPrefab` | `str` |  |
| `prefab` | `prefab` | `str` |  |

### `EnvironmentCollection`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `battle_environment` | `battleEnvironment` | `list` of [`Environment`](#environment) |  |
| `id` | `id` | `str` |  |

### `EpisodeDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `character_quest_line` | `characterQuestLine` | `list` of [`CharacterQuestLine`](#characterquestline) |  |
| `end_time` | `endTime` | `str` | int64 |
| `episode_pass_icon` | `episodePassIcon` | `str` |  |
| `episode_pass_icon_free` | `episodePassIconFree` | `str` |  |
| `episode_pass_icon_premium` | `episodePassIconPremium` | `str` |  |
| `episode_quest_block` | `episodeQuestBlock` | `list` of [`QuestBlockDefinition`](#questblockdefinition) |  |
| `id` | `id` | `str` |  |
| `intro_quest_block` | `introQuestBlock` | `list` of [`QuestBlockDefinition`](#questblockdefinition) |  |
| `objectives_view_background` | `objectivesViewBackground` | `str` |  |
| `premium_immediate_rank_reward_preview` | `premiumImmediateRankRewardPreview` | `list` of [`RankRewardPreview`](#rankrewardpreview) |  |
| `purchase_pass_popup_background` | `purchasePassPopupBackground` | `str` |  |
| `purchase_pass_popup_center_image_back` | `purchasePassPopupCenterImageBack` | `str` |  |
| `purchase_pass_popup_center_image_front` | `purchasePassPopupCenterImageFront` | `str` |  |
| `regular_immediate_rank_reward_preview` | `regularImmediateRankRewardPreview` | `list` of [`RankRewardPreview`](#rankrewardpreview) |  |
| `repeatable_milestone` | `repeatableMilestone` | [`RepeatableMilestone`](#repeatablemilestone) or `None` |  |
| `start_time` | `startTime` | `str` | int64 |
| `title` | `title` | `str` |  |

### `EquipmentDef`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `action_link_lookup` | `actionLinkLookup` | `list` of [`LookupActionLink`](#lookupactionlink) |  |
| `equipment_stat` | `equipmentStat` | [`StatDef`](#statdef) or `None` |  |
| `find_flow_disabled` | `findFlowDisabled` | `bool` |  |
| `icon_key` | `iconKey` | `str` |  |
| `id` | `id` | `str` |  |
| `lookup_mission` | `lookupMission` | `list` of [`LookupMission`](#lookupmission) |  |
| `mark` | `mark` | `str` |  |
| `name_key` | `nameKey` | `str` |  |
| `obtainable_time` | `obtainableTime` | `str` | int64 |
| `raid_immediate_lookup` | `raidImmediateLookup` | `list` of [`LookupMission`](#lookupmission) |  |
| `raid_lookup` | `raidLookup` | `list` of [`LookupMission`](#lookupmission) |  |
| `recipe_id` | `recipeId` | `str` |  |
| `required_level` | `requiredLevel` | `int` |  |
| `required_rarity` | `requiredRarity` | `int` | enum `Rarity` |
| `sell_value` | `sellValue` | [`CurrencyItem`](#currencyitem) or `None` |  |
| `tier` | `tier` | `int` | enum `UnitTier` |
| `type` | `type` | `int` | enum `EquipmentType` |

### `EquipmentSlot`

Held by [`Unit`](#unit), [`UnitBattleStat`](#unitbattlestat).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `equipment_id` | `equipmentId` | `str` |  |
| `slot` | `slot` | `int` |  |

### `EraArenaDefinition`

Held by [`EraDefinition`](#eradefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `daily_rank_reward_preview` | `dailyRankRewardPreview` | `list` of [`RankRewardPreview`](#rankrewardpreview) |  |
| `era_arena_home_environment` | `eraArenaHomeEnvironment` | `str` |  |
| `era_arena_panel_texture` | `eraArenaPanelTexture` | `str` |  |
| `era_battle_environment_collection_id` | `eraBattleEnvironmentCollectionId` | `str` |  |
| `point_structure` | `pointStructure` | [`EraArenaPointStructure`](#eraarenapointstructure) or `None` |  |
| `weekly_rank_reward_preview` | `weeklyRankRewardPreview` | `list` of [`RankRewardPreview`](#rankrewardpreview) |  |

### `EraArenaPlayerProfile`

Held by [`PlayerProfile`](#playerprofile).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `previous_day_rank` | `previousDayRank` | `int` |  |
| `previous_day_squad` | `previousDaySquad` | [`Squad`](#squad) or `None` |  |

### `EraArenaPointStructure`

Held by [`EraArenaDefinition`](#eraarenadefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `attempt` | `attempt` | `int` |  |
| `opponent_missing_health` | `opponentMissingHealth` | [`BannerIncrement`](#bannerincrement) or `None` |  |
| `opponent_missing_protection` | `opponentMissingProtection` | [`BannerIncrement`](#bannerincrement) or `None` |  |
| `player_remaining_health` | `playerRemainingHealth` | [`BannerIncrement`](#bannerincrement) or `None` |  |
| `player_remaining_protection` | `playerRemainingProtection` | [`BannerIncrement`](#bannerincrement) or `None` |  |
| `player_uninjured_unit` | `playerUninjuredUnit` | `int` |  |
| `victory` | `victory` | `int` |  |
| `win_hard` | `winHard` | `int` |  |
| `win_normal` | `winNormal` | `int` |  |

### `EraDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `coliseum` | `coliseum` | [`ColiseumDefinition`](#coliseumdefinition) or `None` |  |
| `end_time_ms` | `endTimeMs` | `str` | int64 |
| `episode` | `episode` | `list` of `str` |  |
| `era_arena` | `eraArena` | [`EraArenaDefinition`](#eraarenadefinition) or `None` |  |
| `era_frame_table` | `eraFrameTable` | `str` |  |
| `era_level` | `eraLevel` | `list` of [`EraLevelDefinition`](#eraleveldefinition) |  |
| `era_shard_count` | `eraShardCount` | `int` |  |
| `era_start_journey_unit_texture` | `eraStartJourneyUnitTexture` | `str` |  |
| `era_start_marquee_texture` | `eraStartMarqueeTexture` | `str` |  |
| `era_start_marquee_texture_background` | `eraStartMarqueeTextureBackground` | `str` |  |
| `era_summary_texture` | `eraSummaryTexture` | `str` |  |
| `era_summary_texture_background` | `eraSummaryTextureBackground` | `str` |  |
| `era_unit_id` | `eraUnitId` | `list` of `str` |  |
| `expected_era_unit_count` | `expectedEraUnitCount` | `int` |  |
| `icon` | `icon` | `str` |  |
| `id` | `id` | `str` |  |
| `journey_unit` | `journeyUnit` | `str` |  |
| `large_icon` | `largeIcon` | `str` |  |
| `loaned_unit` | `loanedUnit` | `list` of [`LoanedUnitEraDefinition`](#loaneduniteradefinition) |  |
| `max_loaned_unit_era_level` | `maxLoanedUnitEraLevel` | `int` |  |
| `missing_journey_unit` | `missingJourneyUnit` | `bool` |  |
| `name_key` | `nameKey` | `str` |  |
| `overcharge_config` | `overchargeConfig` | [`OverchargeConfig`](#overchargeconfig) or `None` |  |
| `shared_category` | `sharedCategory` | `list` of `str` |  |
| `start_time_ms` | `startTimeMs` | `str` | int64 |
| `starting_loaned_unit_era_level` | `startingLoanedUnitEraLevel` | `int` |  |
| `total_era_levels_reward_preview` | `totalEraLevelsRewardPreview` | `list` of [`RankRewardPreview`](#rankrewardpreview) |  |

### `EraLevelDefinition`

Held by [`EraDefinition`](#eradefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `current_ability_level` | `currentAbilityLevel` | `int` |  |
| `current_gear_pieces` | `currentGearPieces` | `int` |  |
| `current_gear_tier` | `currentGearTier` | `int` | enum `UnitTier` |
| `current_relic_tier` | `currentRelicTier` | `int` | enum `RelicTier` |
| `current_unit_level` | `currentUnitLevel` | `int` |  |
| `level` | `level` | `int` |  |
| `major_milestone` | `majorMilestone` | `bool` |  |
| `required_rarity` | `requiredRarity` | `int` | enum `Rarity` |
| `upgrade_recipe_id` | `upgradeRecipeId` | `str` |  |

### `EraUnitStatGroupStatus`

Held by [`EraUnitStatus`](#eraunitstatus), [`LoanedEraUnitStatus`](#loanederaunitstatus), [`UnitBattleStat`](#unitbattlestat).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `level` | `level` | `int` |  |

### `EraUnitStatus`

Held by [`PlayerProfile`](#playerprofile).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `applied_overcharge_points` | `appliedOverchargePoints` | `int` |  |
| `era_level` | `eraLevel` | `int` |  |
| `stat_group_status` | `statGroupStatus` | `list` of [`EraUnitStatGroupStatus`](#eraunitstatgroupstatus) |  |
| `unit_base_id` | `unitBaseId` | `str` |  |

### `EventBonus`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `desc_key` | `descKey` | `str` |  |
| `icon_key` | `iconKey` | `str` |  |
| `id` | `id` | `str` |  |
| `name_key` | `nameKey` | `str` |  |
| `score_modifier` | `scoreModifier` | `float` |  |

### `EventSampling`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `event_id` | `eventId` | `str` |  |
| `non_spender_value` | `nonSpenderValue` | `int` |  |
| `spender_value` | `spenderValue` | `int` |  |

### `Events`

The `/getEvents` response.

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `game_event` | `gameEvent` | `list` of [`GameEvent`](#gameevent) |  |

### `Feat`

Held by [`GameEvent`](#gameevent).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `challenge_id` | `challengeId` | `str` |  |

### `ForcedPlayerSquad`

Held by [`CampaignNodeMission`](#campaignnodemission).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `squad` | `squad` | [`Squad`](#squad) or `None` |  |
| `squad_unit` | `squadUnit` | `list` of [`Unit`](#unit) |  |

### `GalacticBundle`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `info` | `info` | `str` |  |
| `inventory_item` | `inventoryItem` | `list` of [`BucketItem`](#bucketitem) |  |
| `primary_galactic_bundle` | `primaryGalacticBundle` | `bool` |  |
| `tabs` | `tabs` | `list` of [`GalacticBundleTab`](#galacticbundletab) |  |
| `target_player_level` | `targetPlayerLevel` | `int` |  |
| `unit_upgrade` | `unitUpgrade` | `list` of [`UnitUpgrade`](#unitupgrade) |  |

### `GalacticBundleMainElement`

Held by [`GalacticBundleTab`](#galacticbundletab).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `description` | `description` | `str` |  |
| `element_type` | `elementType` | `int` | enum `GalacticBundleMainElementType` |
| `image` | `image` | `str` |  |
| `inventory_type` | `inventoryType` | `int` | enum `GalacticBundleMainElementInventoryType` |
| `page` | `page` | `list` of [`GalacticBundleMainElementPage`](#galacticbundlemainelementpage) |  |
| `title` | `title` | `str` |  |

### `GalacticBundleMainElementPage`

Held by [`GalacticBundleMainElement`](#galacticbundlemainelement).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `description` | `description` | `list` of `str` |  |
| `image` | `image` | `str` |  |
| `sprite` | `sprite` | `list` of `str` |  |
| `title` | `title` | `str` |  |

### `GalacticBundleTab`

Held by [`GalacticBundle`](#galacticbundle).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `image` | `image` | `str` |  |
| `main_element` | `mainElement` | [`GalacticBundleMainElement`](#galacticbundlemainelement) or `None` |  |
| `text` | `text` | `str` |  |

### `GameData`

The `/data` response.

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `ability` | `ability` | `list` of [`Ability`](#ability) |  |
| `ability_decision_tree` | `abilityDecisionTree` | `list` of [`AbilityDecisionTree`](#abilitydecisiontree) |  |
| `artifact_definition` | `artifactDefinition` | `list` of [`ArtifactDefinition`](#artifactdefinition) |  |
| `artifact_tier_definition` | `artifactTierDefinition` | `list` of [`ArtifactTierDefinition`](#artifacttierdefinition) |  |
| `battle_environments` | `battleEnvironments` | `list` of [`BattleEnvironment`](#battleenvironment) |  |
| `battle_targeting_rule` | `battleTargetingRule` | `list` of [`EffectTarget`](#effecttarget) |  |
| `calendar_category_definition` | `calendarCategoryDefinition` | `list` of [`CalendarCategoryDefinition`](#calendarcategorydefinition) |  |
| `campaign` | `campaign` | `list` of [`Campaign`](#campaign) |  |
| `category` | `category` | `list` of [`Category`](#category) |  |
| `challenge` | `challenge` | `list` of [`Challenge`](#challenge) |  |
| `challenge_style` | `challengeStyle` | `list` of [`ChallengeStyle`](#challengestyle) |  |
| `conquest_definition` | `conquestDefinition` | `list` of [`ConquestDefinition`](#conquestdefinition) |  |
| `conquest_mission` | `conquestMission` | `list` of [`ConquestMission`](#conquestmission) |  |
| `consumable_definition` | `consumableDefinition` | `list` of [`ConsumableDefinition`](#consumabledefinition) |  |
| `consumable_tier_definition` | `consumableTierDefinition` | `list` of [`ConsumableTierDefinition`](#consumabletierdefinition) |  |
| `consumable_type` | `consumableType` | `list` of [`ConsumableType`](#consumabletype) |  |
| `cooldown` | `cooldown` | `list` of [`Cooldown`](#cooldown) |  |
| `daily_action_cap` | `dailyActionCap` | `list` of [`DailyActionCap`](#dailyactioncap) |  |
| `daily_login_reward_definition` | `dailyLoginRewardDefinition` | `list` of [`DailyLoginRewardDefinition`](#dailyloginrewarddefinition) |  |
| `datacron_affix_template_set` | `datacronAffixTemplateSet` | `list` of [`DatacronAffixTemplateSet`](#datacronaffixtemplateset) |  |
| `datacron_help_entry` | `datacronHelpEntry` | `list` of [`DatacronHelpEntry`](#datacronhelpentry) |  |
| `datacron_set` | `datacronSet` | `list` of [`DatacronSet`](#datacronset) |  |
| `datacron_template` | `datacronTemplate` | `list` of [`DatacronTemplate`](#datacrontemplate) |  |
| `displayable_enemy` | `displayableEnemy` | `list` of [`UnitDefPreview`](#unitdefpreview) |  |
| `effect` | `effect` | `list` of [`Effect`](#effect) |  |
| `effect_icon_priority` | `effectIconPriority` | `list` of `str` |  |
| `energy_reward` | `energyReward` | `list` of [`EnergyRewardDefinition`](#energyrewarddefinition) |  |
| `environment_collection` | `environmentCollection` | `list` of [`EnvironmentCollection`](#environmentcollection) |  |
| `episode_definition` | `episodeDefinition` | `list` of [`EpisodeDefinition`](#episodedefinition) |  |
| `equipment` | `equipment` | `list` of [`EquipmentDef`](#equipmentdef) |  |
| `era_definition` | `eraDefinition` | `list` of [`EraDefinition`](#eradefinition) |  |
| `event_bonus` | `eventBonus` | `list` of [`EventBonus`](#eventbonus) |  |
| `event_sampling` | `eventSampling` | `list` of [`EventSampling`](#eventsampling) |  |
| `galactic_bundle` | `galacticBundle` | `list` of [`GalacticBundle`](#galacticbundle) |  |
| `guild_banner` | `guildBanner` | [`GuildBannerDef`](#guildbannerdef) or `None` |  |
| `guild_exchange_item` | `guildExchangeItem` | `list` of [`GuildExchangeItem`](#guildexchangeitem) |  |
| `guild_raid` | `guildRaid` | `list` of [`GuildRaid`](#guildraid) |  |
| `guild_raid_global_config` | `guildRaidGlobalConfig` | [`GuildRaidGlobalConfig`](#guildraidglobalconfig) or `None` |  |
| `help_entry` | `helpEntry` | `list` of [`HelpEntry`](#helpentry) |  |
| `lightspeed_token` | `lightspeedToken` | `list` of [`LightspeedTokenDefinition`](#lightspeedtokendefinition) |  |
| `linked_store_item` | `linkedStoreItem` | `list` of [`LinkedStoreItem`](#linkedstoreitem) |  |
| `linking_reward` | `linkingReward` | [`BucketItem`](#bucketitem) or `None` |  |
| `material` | `material` | `list` of [`CraftingMaterialDef`](#craftingmaterialdef) |  |
| `mod_recommendation` | `modRecommendation` | `list` of [`ModRecommendation`](#modrecommendation) |  |
| `mystery_box` | `mysteryBox` | `list` of [`MysteryBoxDefinition`](#mysteryboxdefinition) |  |
| `mystery_stat_mod` | `mysteryStatMod` | `list` of [`MysteryStatModDefinition`](#mysterystatmoddefinition) |  |
| `overcharge_definition` | `overchargeDefinition` | `list` of [`OverchargeDefinition`](#overchargedefinition) |  |
| `overcharge_point_mission_lookup` | `overchargePointMissionLookup` | [`OverchargePointMissionLookupItem`](#overchargepointmissionlookupitem) or `None` |  |
| `overcharge_stat_group` | `overchargeStatGroup` | `list` of [`OverchargeStatGroup`](#overchargestatgroup) |  |
| `persistent_vfx` | `persistentVfx` | `list` of [`PersistentVfx`](#persistentvfx) |  |
| `player_portrait` | `playerPortrait` | `list` of [`PlayerPortraitDefinition`](#playerportraitdefinition) |  |
| `player_title` | `playerTitle` | `list` of [`PlayerTitleDefinition`](#playertitledefinition) |  |
| `power_up_bundle` | `powerUpBundle` | `list` of [`PowerUpBundle`](#powerupbundle) |  |
| `raid_config` | `raidConfig` | `list` of [`GuildRaidConfig`](#guildraidconfig) |  |
| `recipe` | `recipe` | `list` of [`Recipe`](#recipe) |  |
| `recommended_squad` | `recommendedSquad` | `list` of [`RecommendedSquad`](#recommendedsquad) |  |
| `relic_tier_definition` | `relicTierDefinition` | `list` of [`RelicTierDefinition`](#relictierdefinition) |  |
| `requirement` | `requirement` | `list` of [`Requirement`](#requirement) |  |
| `saved_squad_config` | `savedSquadConfig` | `list` of [`SaveSquadConfig`](#savesquadconfig) |  |
| `scavenger_conversion_set` | `scavengerConversionSet` | `list` of [`ConversionSet`](#conversionset) |  |
| `season_definition` | `seasonDefinition` | `list` of [`SeasonDefinition`](#seasondefinition) |  |
| `season_division_definition` | `seasonDivisionDefinition` | `list` of [`SeasonDivisionDefinition`](#seasondivisiondefinition) |  |
| `season_league_definition` | `seasonLeagueDefinition` | `list` of [`SeasonLeagueDefinition`](#seasonleaguedefinition) |  |
| `season_reward_table` | `seasonRewardTable` | `list` of [`SeasonRewardTable`](#seasonrewardtable) |  |
| `skill` | `skill` | `list` of [`SkillDefinition`](#skilldefinition) |  |
| `social_status` | `socialStatus` | [`SocialStatus`](#socialstatus) or `None` |  |
| `starter_guild` | `starterGuild` | `list` of [`StarterGuildDef`](#starterguilddef) |  |
| `stat_mod` | `statMod` | `list` of [`StatModDefinition`](#statmoddefinition) |  |
| `stat_mod_set` | `statModSet` | `list` of [`StatModSetDefinition`](#statmodsetdefinition) |  |
| `stat_progression` | `statProgression` | `list` of [`StatProgression`](#statprogression) |  |
| `table` | `table` | `list` of [`Table`](#table) |  |
| `targeting_set` | `targetingSet` | `list` of [`TargetingSet`](#targetingset) |  |
| `territory_battle_definition` | `territoryBattleDefinition` | `list` of [`TerritoryBattleDefinition`](#territorybattledefinition) |  |
| `territory_tournament_daily_reward_table` | `territoryTournamentDailyRewardTable` | [`TerritoryTournamentDailyRewardTable`](#territorytournamentdailyrewardtable) or `None` |  |
| `territory_tournament_definition` | `territoryTournamentDefinition` | `list` of [`TerritoryTournamentDefinition`](#territorytournamentdefinition) |  |
| `territory_tournament_division_definition` | `territoryTournamentDivisionDefinition` | `list` of [`TerritoryTournamentDivisionDefinition`](#territorytournamentdivisiondefinition) |  |
| `territory_tournament_league_definition` | `territoryTournamentLeagueDefinition` | `list` of [`TerritoryTournamentLeagueDefinition`](#territorytournamentleaguedefinition) |  |
| `territory_war_definition` | `territoryWarDefinition` | `list` of [`TerritoryWarDefinition`](#territorywardefinition) |  |
| `time_zone_change_config` | `timeZoneChangeConfig` | [`TimeZoneChangeConfig`](#timezonechangeconfig) or `None` |  |
| `unit_guide_definition` | `unitGuideDefinition` | `list` of [`UnitGuideDefinition`](#unitguidedefinition) |  |
| `unit_guide_layout` | `unitGuideLayout` | `list` of [`UnitGuideLayout`](#unitguidelayout) |  |
| `units` | `units` | `list` of [`UnitDef`](#unitdef) |  |
| `unlock_announcement_definition` | `unlockAnnouncementDefinition` | `list` of [`UnlockAnnouncementDefinition`](#unlockannouncementdefinition) |  |
| `war_definition` | `warDefinition` | `list` of [`WarDef`](#wardef) |  |
| `xp_table` | `xpTable` | `list` of [`XpTable`](#xptable) |  |

### `GameEvent`

Held by [`Events`](#events), [`Guild`](#guild).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `campaign_element_identifier` | `campaignElementIdentifier` | [`CampaignElementIdentifier`](#campaignelementidentifier) or `None` |  |
| `combat_type` | `combatType` | `int` | enum `CombatType` |
| `conquest_id` | `conquestId` | `str` |  |
| `defensive_squad_type` | `defensiveSquadType` | `int` | enum `SquadType` |
| `defensive_squad_usage_cost_enabled` | `defensiveSquadUsageCostEnabled` | `bool` |  |
| `desc_key` | `descKey` | `str` |  |
| `desc_key_unit_criteria_met` | `descKeyUnitCriteriaMet` | `str` |  |
| `details_type` | `detailsType` | `int` | enum `GameEventDetailsType` |
| `encounter_message` | `encounterMessage` | `list` of [`ContextualMessageGroup`](#contextualmessagegroup) |  |
| `environment` | `environment` | `list` of [`Environment`](#environment) |  |
| `faction_image` | `factionImage` | `str` |  |
| `feat` | `feat` | `list` of [`Feat`](#feat) |  |
| `hide_completed` | `hideCompleted` | `bool` |  |
| `icon` | `icon` | `str` |  |
| `icon_attack` | `iconAttack` | `str` |  |
| `icon_join` | `iconJoin` | `str` |  |
| `icon_set_defense` | `iconSetDefense` | `str` |  |
| `id` | `id` | `str` |  |
| `image` | `image` | `str` |  |
| `image_effect` | `imageEffect` | `str` |  |
| `instance` | `instance` | `list` of [`GameEventInstance`](#gameeventinstance) |  |
| `linked_store_item_id` | `linkedStoreItemId` | `list` of `str` |  |
| `marquee_unit_base_id` | `marqueeUnitBaseId` | `str` |  |
| `marquee_unit_texture` | `marqueeUnitTexture` | `str` |  |
| `name_key` | `nameKey` | `str` |  |
| `preview_key` | `previewKey` | `str` |  |
| `priority` | `priority` | `int` |  |
| `push_notification_desc_key` | `pushNotificationDescKey` | `str` |  |
| `push_notification_title_key` | `pushNotificationTitleKey` | `str` |  |
| `rank_reward_preview` | `rankRewardPreview` | `list` of [`RankRewardPreview`](#rankrewardpreview) |  |
| `review_key` | `reviewKey` | `str` |  |
| `season_def_id` | `seasonDefId` | `str` |  |
| `show_future_events_in_find_flow` | `showFutureEventsInFindFlow` | `bool` |  |
| `squad_type` | `squadType` | `int` | enum `SquadType` |
| `status` | `status` | `int` | enum `GameEventStatus` |
| `summary_key` | `summaryKey` | `str` |  |
| `territory_map_id` | `territoryMapId` | `str` |  |
| `type` | `type` | `int` | enum `GameEventType` |
| `ui_location` | `uiLocation` | `int` | enum `GameEventUILocation` |
| `unlock_requirement_id` | `unlockRequirementId` | `str` |  |
| `unlock_requirement_localization_key` | `unlockRequirementLocalizationKey` | `str` |  |

### `GameEventInstance`

Held by [`GameEvent`](#gameevent).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `campaign_element_identifier` | `campaignElementIdentifier` | [`CampaignElementIdentifier`](#campaignelementidentifier) or `None` |  |
| `defensive_squad_save_time_limit` | `defensiveSquadSaveTimeLimit` | `str` | int64 |
| `defensive_squad_size` | `defensiveSquadSize` | `int` |  |
| `display_end_time` | `displayEndTime` | `str` | int64 |
| `display_start_time` | `displayStartTime` | `str` | int64 |
| `end_time` | `endTime` | `str` | int64 |
| `entry_category_allowed` | `entryCategoryAllowed` | [`EntryCategoryAllowed`](#entrycategoryallowed) or `None` |  |
| `id` | `id` | `str` |  |
| `joined` | `joined` | `bool` |  |
| `linked_event_id` | `linkedEventId` | `list` of `str` |  |
| `rank_reward_preview` | `rankRewardPreview` | `list` of [`RankRewardPreview`](#rankrewardpreview) |  |
| `reward_preview` | `rewardPreview` | `list` of [`BucketItem`](#bucketitem) |  |
| `reward_time` | `rewardTime` | `str` | int64 |
| `roster_refresh_time` | `rosterRefreshTime` | `str` | int64 |
| `start_time` | `startTime` | `str` | int64 |
| `summary_key` | `summaryKey` | `str` |  |
| `supports_push_notifications` | `supportsPushNotifications` | `bool` |  |
| `system_modifier` | `systemModifier` | [`SystemModifier`](#systemmodifier) or `None` |  |
| `time_limited` | `timeLimited` | `bool` |  |
| `unit_daily_usage_cap_key` | `unitDailyUsageCapKey` | `str` |  |

### `GameMetadata`

The `/metadata` response.

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `asset_path` | `assetPath` | `str` |  |
| `asset_subpath` | `assetSubpath` | `str` |  |
| `asset_version` | `assetVersion` | `int` |  |
| `client_cache` | `clientCache` | `list` of [`ClientCacheEntry`](#clientcacheentry) |  |
| `config` | `config` | `list` of [`ConfigEntry`](#configentry) |  |
| `debug_mode` | `debugMode` | `bool` |  |
| `eadp_parameters` | `eadpParameters` | [`EADPParameters`](#eadpparameters) or `None` |  |
| `gamedata_revision` | `gamedataRevision` | `str` |  |
| `latest_gamedata_version` | `latestGamedataVersion` | `str` |  |
| `latest_localization_bundle_version` | `latestLocalizationBundleVersion` | `str` |  |
| `latest_localization_revision` | `latestLocalizationRevision` | `str` |  |
| `latest_segmented_content_version` | `latestSegmentedContentVersion` | `str` |  |
| `mono_extra_memory_allocation_divisor` | `monoExtraMemoryAllocationDivisor` | `int` |  |
| `quality_data` | `qualityData` | [`ClientQualityData`](#clientqualitydata) or `None` |  |
| `resource_cache_memory_limit` | `resourceCacheMemoryLimit` | `int` |  |
| `server_property` | `serverProperty` | `list` of [`ServerProperty`](#serverproperty) |  |
| `server_timestamp` | `serverTimestamp` | `str` | int64 |
| `server_version` | `serverVersion` | `str` |  |
| `tex_format` | `texFormat` | `str` |  |

### `GraduatingTerritoryReward`

Held by [`TerritoryWarPointStructure`](#territorywarpointstructure).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `defend_number` | `defendNumber` | `int` |  |
| `reward` | `reward` | [`TerritoryReward`](#territoryreward) or `None` |  |

### `Guild`

`Guild` in the Comlink schema.

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `guild_events` | `guildEvents` | `list` of [`GameEvent`](#gameevent) |  |
| `inventory` | `inventory` | [`GuildInventory`](#guildinventory) or `None` |  |
| `invite_status` | `inviteStatus` | `list` of [`GuildInviteStatus`](#guildinvitestatus) |  |
| `last_raid_points_summary` | `lastRaidPointsSummary` | `list` of [`GuildRaidPointsSummary`](#guildraidpointssummary) |  |
| `member` | `member` | `list` of [`GuildMember`](#guildmember) |  |
| `next_challenges_refresh` | `nextChallengesRefresh` | `str` | int64 |
| `profile` | `profile` | [`GuildProfile`](#guildprofile) or `None` |  |
| `progress` | `progress` | [`GuildProgress`](#guildprogress) or `None` |  |
| `raid_result` | `raidResult` | `list` of [`GuildRaidResult`](#guildraidresult) |  |
| `raid_status` | `raidStatus` | `list` of [`GuildRaidStatus`](#guildraidstatus) |  |
| `recent_raid_result` | `recentRaidResult` | `list` of [`GuildRaidResult`](#guildraidresult) |  |
| `recent_territory_battle_result` | `recentTerritoryBattleResult` | `list` of [`TerritoryBattleResult`](#territorybattleresult) |  |
| `recent_territory_war_result` | `recentTerritoryWarResult` | `list` of [`TerritoryWarResult`](#territorywarresult) |  |
| `room_available` | `roomAvailable` | `list` of [`RoomData`](#roomdata) |  |
| `stat` | `stat` | `list` of [`GuildStat`](#guildstat) |  |
| `territory_battle_result` | `territoryBattleResult` | `list` of [`TerritoryBattleResult`](#territorybattleresult) |  |
| `territory_battle_status` | `territoryBattleStatus` | `list` of [`TerritoryBattleStatus`](#territorybattlestatus) |  |
| `territory_war_status` | `territoryWarStatus` | `list` of [`TerritoryWarStatus`](#territorywarstatus) |  |

### `GuildBannerColorDef`

Held by [`GuildBannerDef`](#guildbannerdef).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `background_color` | `backgroundColor` | `str` |  |
| `hidden` | `hidden` | `bool` |  |
| `id` | `id` | `str` |  |
| `tint_color` | `tintColor` | `str` |  |

### `GuildBannerDef`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `color` | `color` | `list` of [`GuildBannerColorDef`](#guildbannercolordef) |  |
| `logo` | `logo` | `list` of `str` |  |
| `logo_definition` | `logoDefinition` | `list` of [`GuildBannerLogoDef`](#guildbannerlogodef) |  |

### `GuildBannerLogoDef`

Held by [`GuildBannerDef`](#guildbannerdef).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `hidden` | `hidden` | `bool` |  |
| `id` | `id` | `str` |  |
| `logo` | `logo` | `str` |  |
| `ui_logo` | `uiLogo` | `str` |  |

### `GuildEventTracker`

Held by [`GuildProfile`](#guildprofile).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `completed_stars` | `completedStars` | `str` | int64 |
| `definition_id` | `definitionId` | `str` |  |
| `end_time` | `endTime` | `str` | int64 |

### `GuildExchangeItem`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `item` | `item` | [`BucketItem`](#bucketitem) or `None` |  |

### `GuildInventory`

Held by [`Guild`](#guild).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `currency_item` | `currencyItem` | `list` of [`CurrencyItem`](#currencyitem) |  |
| `current_daily_limit` | `currentDailyLimit` | `list` of [`CurrencyItem`](#currencyitem) |  |

### `GuildInviteStatus`

Held by [`Guild`](#guild).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `expire_time` | `expireTime` | `str` | int64 |
| `guild_id` | `guildId` | `str` |  |
| `last_active_time` | `lastActiveTime` | `str` | int64 |
| `leader_unit` | `leaderUnit` | [`Unit`](#unit) or `None` |  |
| `player_id` | `playerId` | `str` |  |
| `player_level` | `playerLevel` | `int` |  |
| `player_name` | `playerName` | `str` |  |
| `player_portrait_id` | `playerPortraitId` | `str` |  |
| `sent_time` | `sentTime` | `str` | int64 |
| `territory_tournament_league_id` | `territoryTournamentLeagueId` | `str` |  |
| `type` | `type` | `int` | enum `GuildInviteType` |

### `GuildLeaderboard`

Held by [`GuildLeaderboardResponse`](#guildleaderboardresponse).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `guild` | `guild` | `list` of [`GuildProfile`](#guildprofile) |  |
| `leaderboard_id` | `leaderboardId` | [`GuildLeaderboardId`](#guildleaderboardid) or `None` |  |
| `reset_timestamp` | `resetTimestamp` | `str` | int64 |

### `GuildLeaderboardId`

Held by [`GuildLeaderboard`](#guildleaderboard).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `def_id` | `defId` | `str` |  |
| `leaderboard_type` | `leaderboardType` | `int` | enum `GuildLeaderboardType` |
| `month_offset` | `monthOffset` | `int` |  |

### `GuildLeaderboardResponse`

The `/getGuildLeaderboard` response.

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `leaderboard` | `leaderboard` | `list` of [`GuildLeaderboard`](#guildleaderboard) |  |

### `GuildMember`

Held by [`Guild`](#guild).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `character_galactic_power` | `characterGalacticPower` | `str` | int64 |
| `galactic_power` | `galacticPower` | `str` | int64 |
| `guild_join_time` | `guildJoinTime` | `str` | int64 |
| `guild_xp` | `guildXp` | `int` |  |
| `last_activity_time` | `lastActivityTime` | `str` | int64 |
| `league_id` | `leagueId` | `str` |  |
| `lifetime_season_score` | `lifetimeSeasonScore` | `str` | int64 |
| `member_contribution` | `memberContribution` | `list` of [`GuildMemberContribution`](#guildmembercontribution) |  |
| `member_level` | `memberLevel` | `int` | enum `GuildMemberLevel` |
| `nucleus_id` | `nucleusId` | `str` |  |
| `player_id` | `playerId` | `str` |  |
| `player_level` | `playerLevel` | `int` |  |
| `player_name` | `playerName` | `str` |  |
| `player_portrait` | `playerPortrait` | `str` |  |
| `player_title` | `playerTitle` | `str` |  |
| `season_status` | `seasonStatus` | `list` of [`SeasonStatus`](#seasonstatus) |  |
| `ship_galactic_power` | `shipGalacticPower` | `str` | int64 |

### `GuildMemberContribution`

Held by [`GuildMember`](#guildmember).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `current_value` | `currentValue` | `str` | int64 |
| `lifetime_value` | `lifetimeValue` | `str` | int64 |
| `type` | `type` | `int` | enum `MemberContributionType` |

### `GuildProfile`

Held by [`Guild`](#guild), [`GuildLeaderboard`](#guildleaderboard), [`GuildSearchResults`](#guildsearchresults).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `auto_launch_config` | `autoLaunchConfig` | [`GuildRaidLaunchConfig`](#guildraidlaunchconfig) or `None` |  |
| `banner_color_id` | `bannerColorId` | `str` |  |
| `banner_logo_id` | `bannerLogoId` | `str` |  |
| `chat_channel_id` | `chatChannelId` | `str` |  |
| `enrollment_status` | `enrollmentStatus` | `int` | enum `EnrollmentStatus` |
| `external_message_key` | `externalMessageKey` | `str` |  |
| `guild_event_tracker` | `guildEventTracker` | `list` of [`GuildEventTracker`](#guildeventtracker) |  |
| `guild_galactic_power` | `guildGalacticPower` | `str` | int64 |
| `guild_galactic_power_for_requirement` | `guildGalacticPowerForRequirement` | `str` | int64 |
| `guild_type` | `guildType` | `str` |  |
| `id` | `id` | `str` |  |
| `leaderboard_score` | `leaderboardScore` | `str` | int64 |
| `level` | `level` | `int` |  |
| `level_requirement` | `levelRequirement` | `int` |  |
| `logo_background` | `logoBackground` | `str` |  |
| `member_count` | `memberCount` | `int` |  |
| `member_max` | `memberMax` | `int` |  |
| `message_criteria_key` | `messageCriteriaKey` | `list` of `str` |  |
| `name` | `name` | `str` |  |
| `raid_launch_config` | `raidLaunchConfig` | `list` of [`GuildRaidLaunchConfig`](#guildraidlaunchconfig) |  |
| `raid_win` | `raidWin` | `int` |  |
| `rank` | `rank` | `int` |  |
| `single_launch_config` | `singleLaunchConfig` | [`GuildRaidLaunchConfig`](#guildraidlaunchconfig) or `None` |  |
| `trophy` | `trophy` | `int` |  |

### `GuildProgress`

Held by [`Guild`](#guild).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `raid_progress` | `raidProgress` | `list` of [`GuildRaidProgress`](#guildraidprogress) |  |

### `GuildRaid`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `audio_defeat_key` | `audioDefeatKey` | `str` |  |
| `audio_victory_key` | `audioVictoryKey` | `str` |  |
| `campaign_element_identifier` | `campaignElementIdentifier` | [`CampaignElementIdentifier`](#campaignelementidentifier) or `None` |  |
| `currency_reward` | `currencyReward` | `list` of `str` |  |
| `desc_key` | `descKey` | `str` |  |
| `guild_rewards_require_attempt` | `guildRewardsRequireAttempt` | `bool` |  |
| `icon_prefab` | `iconPrefab` | `str` |  |
| `id` | `id` | `str` |  |
| `image` | `image` | `str` |  |
| `info_image` | `infoImage` | `str` |  |
| `legacy_raid` | `legacyRaid` | `bool` |  |
| `lockout` | `lockout` | [`GuildRaidLockout`](#guildraidlockout) or `None` |  |
| `name_key` | `nameKey` | `str` |  |
| `portrait_icon` | `portraitIcon` | `str` |  |
| `priority` | `priority` | `int` |  |
| `promotion_key` | `promotionKey` | `str` |  |
| `raid_sim` | `raidSim` | [`GuildRaidSim`](#guildraidsim) or `None` |  |
| `squad_type` | `squadType` | `int` | enum `SquadType` |
| `summary_key` | `summaryKey` | `str` |  |

### `GuildRaidConfig`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `raid_duration` | `raidDuration` | `str` | int64 |
| `raid_type` | `raidType` | `int` | enum `GuildRaidType` |
| `roster_refresh` | `rosterRefresh` | [`GuildRaidRosterRefresh`](#guildraidrosterrefresh) or `None` |  |
| `roster_refresh_type` | `rosterRefreshType` | `int` | enum `GuildRaidRosterRefreshType` |

### `GuildRaidGlobalConfig`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `guild_raid_lockout` | `guildRaidLockout` | [`GuildRaidLockout`](#guildraidlockout) or `None` |  |
| `late_entry_participation_lockout_seconds` | `lateEntryParticipationLockoutSeconds` | `str` | int64 |

### `GuildRaidLaunchConfig`

Held by [`GuildProfile`](#guildprofile).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `auto_launch` | `autoLaunch` | `bool` |  |
| `auto_launch_immediately` | `autoLaunchImmediately` | `bool` |  |
| `auto_launch_time` | `autoLaunchTime` | `str` | int64 |
| `auto_sim_enabled` | `autoSimEnabled` | `bool` |  |
| `campaign_mission_identifier` | `campaignMissionIdentifier` | [`CampaignElementIdentifier`](#campaignelementidentifier) or `None` |  |
| `immediate` | `immediate` | `bool` |  |
| `join_period_duration` | `joinPeriodDuration` | `str` | int64 |
| `raid_id` | `raidId` | `str` |  |
| `scheduled_utc_offset_seconds` | `scheduledUtcOffsetSeconds` | `str` | int64 |

### `GuildRaidLockout`

Held by [`GuildRaid`](#guildraid), [`GuildRaidGlobalConfig`](#guildraidglobalconfig).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `lockout_end_time` | `lockoutEndTime` | `str` | int64 |
| `lockout_start_time` | `lockoutStartTime` | `str` | int64 |

### `GuildRaidPointsSummary`

Held by [`Guild`](#guild).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `identifier` | `identifier` | [`CampaignElementIdentifier`](#campaignelementidentifier) or `None` |  |
| `total_points` | `totalPoints` | `str` | int64 |

### `GuildRaidProgress`

Held by [`GuildProgress`](#guildprogress).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `identifier` | `identifier` | [`CampaignElementIdentifier`](#campaignelementidentifier) or `None` |  |
| `progress` | `progress` | `int` | enum `CampaignElementProgress` |
| `win_count` | `winCount` | `int` |  |

### `GuildRaidResult`

Held by [`Guild`](#guild).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `cached_rewards` | `cachedRewards` | [`CachedRaidRewards`](#cachedraidrewards) or `None` |  |
| `duration` | `duration` | `str` | int64 |
| `encounter_progress` | `encounterProgress` | `list` of `str` | int64 |
| `end_time` | `endTime` | `str` | int64 |
| `guild_reward_score` | `guildRewardScore` | `str` | int64 |
| `identifier` | `identifier` | [`CampaignElementIdentifier`](#campaignelementidentifier) or `None` |  |
| `outcome` | `outcome` | `int` | enum `RaidOutcome` |
| `participation_lockout_time` | `participationLockoutTime` | `str` | int64 |
| `progress` | `progress` | `float` |  |
| `raid_id` | `raidId` | `str` |  |
| `raid_member` | `raidMember` | `list` of [`RaidMember`](#raidmember) |  |

### `GuildRaidRosterRefresh`

Held by [`GuildRaidConfig`](#guildraidconfig).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `type` | `type` | `str` |  |
| `value` | `value` | `list` of `int` |  |

### `GuildRaidSim`

Held by [`GuildRaid`](#guildraid).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `campaign_element_identifier` | `campaignElementIdentifier` | [`CampaignElementIdentifier`](#campaignelementidentifier) or `None` |  |
| `requirement_id` | `requirementId` | `str` |  |
| `sim_reward` | `simReward` | `list` of [`BucketItem`](#bucketitem) |  |

### `GuildRaidStatus`

Held by [`Guild`](#guild).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `activate_time_ms` | `activateTimeMs` | `str` | int64 |
| `cached_rewards` | `cachedRewards` | [`CachedRaidRewards`](#cachedraidrewards) or `None` |  |
| `claimed_immediate_rewards` | `claimedImmediateRewards` | `list` of `int` |  |
| `current_encounter_points_scored` | `currentEncounterPointsScored` | `int` |  |
| `eligible_for_rewards` | `eligibleForRewards` | `bool` |  |
| `encounter_id` | `encounterId` | `str` |  |
| `exhausted_datacron_id` | `exhaustedDatacronId` | `list` of `str` |  |
| `expire_time` | `expireTime` | `str` | int64 |
| `forbid_late_entry` | `forbidLateEntry` | `bool` |  |
| `guild_reward_score` | `guildRewardScore` | `str` | int64 |
| `has_player_participated` | `hasPlayerParticipated` | `bool` |  |
| `identifier` | `identifier` | [`CampaignElementIdentifier`](#campaignelementidentifier) or `None` |  |
| `ineligible_member_id` | `ineligibleMemberId` | `list` of `str` |  |
| `instance_id` | `instanceId` | `str` |  |
| `join_period_end_time_ms` | `joinPeriodEndTimeMs` | `str` | int64 |
| `last_encounter_id_player_participated` | `lastEncounterIdPlayerParticipated` | `str` |  |
| `opponent_unit_state` | `opponentUnitState` | `list` of [`BattleUnitState`](#battleunitstate) |  |
| `player_unit_state` | `playerUnitState` | `list` of [`BattleUnitState`](#battleunitstate) |  |
| `raid_id` | `raidId` | `str` |  |
| `raid_member` | `raidMember` | `list` of [`RaidMember`](#raidmember) |  |
| `raid_state` | `raidState` | `int` | enum `RaidState` |
| `roster_refresh_time` | `rosterRefreshTime` | `str` | int64 |
| `tally_end_time` | `tallyEndTime` | `str` | int64 |

### `GuildSearchResults`

The `/getGuilds` response.

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `guild` | `guild` | `list` of [`GuildProfile`](#guildprofile) |  |
| `include_starter_guild` | `includeStarterGuild` | `bool` |  |
| `total_records` | `totalRecords` | `int` |  |

### `GuildStat`

Held by [`Guild`](#guild).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `value` | `value` | `str` | int64 |

### `HelpEntry`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `int` | enum `HelpType` |
| `tile` | `tile` | `list` of [`HelpTile`](#helptile) |  |

### `HelpTile`

Held by [`HelpEntry`](#helpentry).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `image` | `image` | `str` |  |
| `text_key` | `textKey` | `str` |  |
| `title_key` | `titleKey` | `str` |  |

### `LeaderboardData`

Held by [`LeaderboardResponse`](#leaderboardresponse).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `player` | `player` | `list` of [`LeaderboardPlayer`](#leaderboardplayer) |  |
| `player_status` | `playerStatus` | [`LeaderboardStatus`](#leaderboardstatus) or `None` |  |

### `LeaderboardGuild`

Held by [`LeaderboardPlayer`](#leaderboardplayer).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `banner_color_id` | `bannerColorId` | `str` |  |
| `banner_logo_id` | `bannerLogoId` | `str` |  |
| `guild_type_id` | `guildTypeId` | `str` |  |
| `id` | `id` | `str` |  |
| `name` | `name` | `str` |  |

### `LeaderboardPlayer`

Held by [`LeaderboardData`](#leaderboarddata), [`LeaderboardResponse`](#leaderboardresponse).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `guild` | `guild` | [`LeaderboardGuild`](#leaderboardguild) or `None` |  |
| `id` | `id` | `str` |  |
| `is_fake` | `isFake` | `bool` |  |
| `level` | `level` | `int` |  |
| `name` | `name` | `str` |  |
| `player_rating` | `playerRating` | [`PlayerRating`](#playerrating) or `None` |  |
| `portrait` | `portrait` | `str` |  |
| `power` | `power` | `int` |  |
| `pvp_status` | `pvpStatus` | [`LeaderboardStatus`](#leaderboardstatus) or `None` |  |
| `season_league_id` | `seasonLeagueId` | `str` |  |
| `seasons_lifetime_score` | `seasonsLifetimeScore` | `str` | int64 |
| `squad_unit` | `squadUnit` | `list` of [`Unit`](#unit) |  |
| `tier` | `tier` | `int` |  |
| `title` | `title` | `str` |  |

### `LeaderboardResponse`

The `/getLeaderboard` response.

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `leaderboard` | `leaderboard` | `list` of [`LeaderboardData`](#leaderboarddata) |  |
| `player` | `player` | `list` of [`LeaderboardPlayer`](#leaderboardplayer) |  |
| `player_status` | `playerStatus` | [`LeaderboardStatus`](#leaderboardstatus) or `None` |  |

### `LeaderboardStatus`

Held by [`LeaderboardData`](#leaderboarddata), [`LeaderboardPlayer`](#leaderboardplayer), [`LeaderboardResponse`](#leaderboardresponse).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `rank` | `rank` | `int` |  |
| `rank_delta` | `rankDelta` | `int` |  |
| `score` | `score` | `int` |  |
| `score_delta` | `scoreDelta` | `int` |  |
| `tier` | `tier` | `int` |  |

### `LeagueDivisionRewardPreview`

Held by [`SeasonLeagueReference`](#seasonleaguereference).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `detailed_reward` | `detailedReward` | `list` of [`BucketItem`](#bucketitem) |  |
| `division` | `division` | `int` |  |
| `primary_reward` | `primaryReward` | `list` of [`BucketItem`](#bucketitem) |  |

### `LightspeedTokenDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `action_link_lookup` | `actionLinkLookup` | `list` of [`LookupActionLink`](#lookupactionlink) |  |
| `applicable_unit_defs` | `applicableUnitDefs` | `list` of `str` |  |
| `combat_type` | `combatType` | `int` | enum `CombatType` |
| `description_key` | `descriptionKey` | `str` |  |
| `dismantling_reward` | `dismantlingReward` | `list` of [`BucketItem`](#bucketitem) |  |
| `exclude_tag` | `excludeTag` | `list` of `str` |  |
| `id` | `id` | `str` |  |
| `include_tag` | `includeTag` | `list` of `str` |  |
| `lookup_mission` | `lookupMission` | `list` of [`LookupMission`](#lookupmission) |  |
| `name_key` | `nameKey` | `str` |  |
| `raid_immediate_lookup` | `raidImmediateLookup` | `list` of [`LookupMission`](#lookupmission) |  |
| `raid_lookup` | `raidLookup` | `list` of [`LookupMission`](#lookupmission) |  |
| `release_era_tag` | `releaseEraTag` | `str` |  |
| `token_image` | `tokenImage` | `str` |  |
| `token_tier_large_sprite` | `tokenTierLargeSprite` | `str` |  |
| `token_tier_small_sprite` | `tokenTierSmallSprite` | `str` |  |
| `unit_upgrade` | `unitUpgrade` | [`UnitUpgrade`](#unitupgrade) or `None` |  |

### `LinkedStoreItem`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `contextual_store_item` | `contextualStoreItem` | `list` of [`ContextualStoreItem`](#contextualstoreitem) |  |
| `link_id` | `linkId` | `str` |  |
| `store_item` | `storeItem` | `list` of `str` |  |
| `type` | `type` | `int` | enum `LinkedStoreItemType` |

### `LoanedEraUnitStatus`

Held by [`PlayerProfile`](#playerprofile).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `applied_overcharge_points` | `appliedOverchargePoints` | `int` |  |
| `stat_group_status` | `statGroupStatus` | `list` of [`EraUnitStatGroupStatus`](#eraunitstatgroupstatus) |  |
| `unit_base_id` | `unitBaseId` | `str` |  |

### `LoanedUnitEraDefinition`

Held by [`EraDefinition`](#eradefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `expire_time` | `expireTime` | `str` | int64 |
| `id` | `id` | `str` |  |

### `LookupActionLink`

Held by [`CraftingMaterialDef`](#craftingmaterialdef), [`EquipmentDef`](#equipmentdef), [`LightspeedTokenDefinition`](#lightspeedtokendefinition), [`OverchargePointMissionLookupItem`](#overchargepointmissionlookupitem), [`StatModDefinition`](#statmoddefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `action_link` | `actionLink` | [`ActionLink`](#actionlink) or `None` |  |
| `desk_key` | `deskKey` | `str` |  |

### `LookupMission`

Held by [`CraftingMaterialDef`](#craftingmaterialdef), [`EquipmentDef`](#equipmentdef), [`LightspeedTokenDefinition`](#lightspeedtokendefinition), [`OverchargePointMissionLookupItem`](#overchargepointmissionlookupitem), [`StatModDefinition`](#statmoddefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `mission_identifier` | `missionIdentifier` | [`CampaignElementIdentifier`](#campaignelementidentifier) or `None` |  |
| `requirement_id` | `requirementId` | `list` of `str` |  |

### `MandatoryDatacron`

Held by [`EntryCategoryAllowed`](#entrycategoryallowed).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `min_level` | `minLevel` | `int` |  |
| `set_id` | `setId` | `int` |  |
| `template_id` | `templateId` | `str` |  |

### `MandatoryRosterUnit`

Held by [`EntryCategoryAllowed`](#entrycategoryallowed).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `slot` | `slot` | `int` |  |

### `MessageContextData`

Held by [`ContextualMessage`](#contextualmessage).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `reward_preview` | `rewardPreview` | `list` of [`BucketItem`](#bucketitem) |  |

### `MessageDialog`

Held by [`Ability`](#ability).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `desc_key` | `descKey` | `str` |  |
| `title_key` | `titleKey` | `str` |  |

### `MissionGrantedAbility`

Held by [`ArtifactDefinition`](#artifactdefinition), [`BattleDetails`](#battledetails), [`CampaignNodeMission`](#campaignnodemission), [`ConsumableDefinition`](#consumabledefinition), [`RaidModifier`](#raidmodifier), [`TerritoryBattleDefinition`](#territorybattledefinition), [`TerritoryReconZoneDefinition`](#territoryreconzonedefinition), [`TerritoryTournamentDefinition`](#territorytournamentdefinition) and 2 more.

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `ability_id` | `abilityId` | `str` |  |
| `condition_desc_key` | `conditionDescKey` | `str` |  |
| `modifier_data` | `modifierData` | [`AbilityModifierData`](#abilitymodifierdata) or `None` |  |
| `overlay_sprite_name` | `overlaySpriteName` | `str` |  |
| `rank_label_override_key` | `rankLabelOverrideKey` | `str` |  |
| `show_in_platoon_view` | `showInPlatoonView` | `bool` |  |
| `target_rule_id` | `targetRuleId` | `str` |  |
| `unlock_requirement` | `unlockRequirement` | [`Requirement`](#requirement) or `None` |  |
| `use_overlay_icon` | `useOverlayIcon` | `bool` |  |
| `zones_to_apply_to` | `zonesToApplyTo` | `list` of `str` |  |

### `ModRecommendation`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `primary_stat_recommendation` | `primaryStatRecommendation` | `list` of [`ModRecommendationPrimaryStat`](#modrecommendationprimarystat) |  |
| `secondary_stat_recommendation` | `secondaryStatRecommendation` | `list` of `int` | enum `UnitStat` |
| `set_recommendation` | `setRecommendation` | `list` of [`ModRecommendationSetBonus`](#modrecommendationsetbonus) |  |
| `tip_key` | `tipKey` | `str` |  |

### `ModRecommendationPrimaryStat`

Held by [`ModRecommendation`](#modrecommendation).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `slot` | `slot` | `int` | enum `StatModSlot` |
| `stat` | `stat` | `list` of `int` | enum `UnitStat` |

### `ModRecommendationSetBonus`

Held by [`ModRecommendation`](#modrecommendation).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `mod_set_id` | `modSetId` | `str` |  |
| `quantity` | `quantity` | `int` |  |

### `ModifierItem`

Held by [`ScaleItemModifier`](#scaleitemmodifier).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `category` | `category` | `str` |  |
| `id` | `id` | `str` |  |
| `material_type` | `materialType` | `int` | enum `MaterialType` |
| `type` | `type` | `int` | enum `ItemType` |

### `ModifierLocation`

Held by [`SystemModifier`](#systemmodifier).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `identifier` | `identifier` | `str` |  |
| `type` | `type` | `int` | enum `ModifierLocationType` |

### `MysteryBoxDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `desc_key` | `descKey` | `str` |  |
| `details_desc_key` | `detailsDescKey` | `str` |  |
| `details_title_key` | `detailsTitleKey` | `str` |  |
| `icon_text_key` | `iconTextKey` | `str` |  |
| `id` | `id` | `str` |  |
| `preview_item` | `previewItem` | `list` of [`BucketItem`](#bucketitem) |  |
| `show_primary_rewards` | `showPrimaryRewards` | `bool` |  |
| `texture` | `texture` | `str` |  |
| `title_key` | `titleKey` | `str` |  |

### `MysteryStatModDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `desc_key` | `descKey` | `str` |  |
| `id` | `id` | `str` |  |
| `max_rarity` | `maxRarity` | `int` | enum `Rarity` |
| `max_tier` | `maxTier` | `int` | enum `StatModTier` |
| `min_rarity` | `minRarity` | `int` | enum `Rarity` |
| `min_tier` | `minTier` | `int` | enum `StatModTier` |
| `set_id` | `setId` | `str` |  |
| `slot` | `slot` | `list` of `int` | enum `StatModSlot` |
| `slot_old` | `slotOld` | `int` | enum `StatModSlot` |

### `OverchargeConfig`

Held by [`EraDefinition`](#eradefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `max_points` | `maxPoints` | `int` |  |
| `overcharge_id` | `overchargeId` | `str` |  |
| `recommendation` | `recommendation` | `list` of [`OverchargeRecommendation`](#overchargerecommendation) |  |

### `OverchargeDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `levels_per_tier_table_id` | `levelsPerTierTableId` | `str` |  |
| `stat_group_id` | `statGroupId` | `list` of `str` |  |

### `OverchargePointMissionLookupItem`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `action_link_lookup` | `actionLinkLookup` | `list` of [`LookupActionLink`](#lookupactionlink) |  |
| `mission_lookup` | `missionLookup` | `list` of [`LookupMission`](#lookupmission) |  |
| `raid_immediate_lookup` | `raidImmediateLookup` | `list` of [`LookupMission`](#lookupmission) |  |
| `raid_lookup` | `raidLookup` | `list` of [`LookupMission`](#lookupmission) |  |

### `OverchargeRecommendation`

Held by [`OverchargeConfig`](#overchargeconfig).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `stat_group_id` | `statGroupId` | `list` of `str` |  |
| `unit_id` | `unitId` | `str` |  |

### `OverchargeStatGroup`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `icon` | `icon` | `str` |  |
| `id` | `id` | `str` |  |
| `name_key` | `nameKey` | `str` |  |
| `tier` | `tier` | `list` of [`OverchargeStatGroupTier`](#overchargestatgrouptier) |  |

### `OverchargeStatGroupTier`

Held by [`OverchargeStatGroup`](#overchargestatgroup).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `level_cost` | `levelCost` | `int` |  |
| `stat_progression` | `statProgression` | [`StatProgression`](#statprogression) or `None` |  |

### `PersistentVfx`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `line_override` | `lineOverride` | `str` |  |
| `prefab` | `prefab` | `str` |  |
| `priority` | `priority` | `int` |  |

### `PersistentVfxReference`

Held by [`Effect`](#effect).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |

### `PlayerArenaProfile`

The `/playerArena` response.

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `ally_code` | `allyCode` | `str` | int64 |
| `level` | `level` | `int` |  |
| `lifetime_season_score` | `lifetimeSeasonScore` | `str` | int64 |
| `local_time_zone_offset_minutes` | `localTimeZoneOffsetMinutes` | `int` |  |
| `name` | `name` | `str` |  |
| `nucleus_id` | `nucleusId` | `str` |  |
| `player_id` | `playerId` | `str` |  |
| `player_rating` | `playerRating` | [`PlayerRating`](#playerrating) or `None` |  |
| `pvp_profile` | `pvpProfile` | `list` of [`PlayerPvpProfile`](#playerpvpprofile) |  |

### `PlayerPortrait`

Held by [`PlayerProfile`](#playerprofile).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |

### `PlayerPortraitDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `desc_key` | `descKey` | `str` |  |
| `hidden` | `hidden` | `bool` |  |
| `icon` | `icon` | `str` |  |
| `id` | `id` | `str` |  |
| `name_key` | `nameKey` | `str` |  |
| `obtainable` | `obtainable` | `bool` |  |

### `PlayerProfile`

The `/player` response.

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `ally_code` | `allyCode` | `str` | int64 |
| `datacron` | `datacron` | `list` of [`Datacron`](#datacron) |  |
| `era_arena_profile` | `eraArenaProfile` | [`EraArenaPlayerProfile`](#eraarenaplayerprofile) or `None` |  |
| `era_status_id` | `eraStatusId` | `str` |  |
| `era_unit_status` | `eraUnitStatus` | `list` of [`EraUnitStatus`](#eraunitstatus) |  |
| `guild_banner_color` | `guildBannerColor` | `str` |  |
| `guild_banner_logo` | `guildBannerLogo` | `str` |  |
| `guild_id` | `guildId` | `str` |  |
| `guild_logo_background` | `guildLogoBackground` | `str` |  |
| `guild_name` | `guildName` | `str` |  |
| `guild_type_id` | `guildTypeId` | `str` |  |
| `last_activity_time` | `lastActivityTime` | `str` | int64 |
| `level` | `level` | `int` |  |
| `lifetime_season_score` | `lifetimeSeasonScore` | `str` | int64 |
| `loaned_era_unit_status` | `loanedEraUnitStatus` | `list` of [`LoanedEraUnitStatus`](#loanederaunitstatus) |  |
| `loaned_unit_era_level` | `loanedUnitEraLevel` | `int` |  |
| `local_time_zone_offset_minutes` | `localTimeZoneOffsetMinutes` | `int` |  |
| `name` | `name` | `str` |  |
| `nucleus_id` | `nucleusId` | `str` |  |
| `overcharge_points` | `overchargePoints` | `int` |  |
| `player_id` | `playerId` | `str` |  |
| `player_rating` | `playerRating` | [`PlayerRating`](#playerrating) or `None` |  |
| `profile_stat` | `profileStat` | `list` of [`PlayerProfileStat`](#playerprofilestat) |  |
| `pvp_profile` | `pvpProfile` | `list` of [`PlayerPvpProfile`](#playerpvpprofile) |  |
| `roster_unit` | `rosterUnit` | `list` of [`Unit`](#unit) |  |
| `season_status` | `seasonStatus` | `list` of [`SeasonStatus`](#seasonstatus) |  |
| `selected_player_portrait` | `selectedPlayerPortrait` | [`PlayerPortrait`](#playerportrait) or `None` |  |
| `selected_player_title` | `selectedPlayerTitle` | [`PlayerTitle`](#playertitle) or `None` |  |
| `unlocked_player_portrait` | `unlockedPlayerPortrait` | `list` of [`PlayerPortrait`](#playerportrait) |  |
| `unlocked_player_title` | `unlockedPlayerTitle` | `list` of [`PlayerTitle`](#playertitle) |  |

### `PlayerProfileStat`

Held by [`PlayerProfile`](#playerprofile).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `index` | `index` | `int` |  |
| `name_key` | `nameKey` | `str` |  |
| `value` | `value` | `str` | int64 |
| `version_key` | `versionKey` | `str` |  |

### `PlayerPvpProfile`

Held by [`PlayerArenaProfile`](#playerarenaprofile), [`PlayerProfile`](#playerprofile).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `event_id` | `eventId` | `str` |  |
| `rank` | `rank` | `int` |  |
| `squad` | `squad` | [`Squad`](#squad) or `None` |  |
| `tab` | `tab` | `int` | enum `PlayerProfileTab` |

### `PlayerRankStatus`

Held by [`PlayerRating`](#playerrating).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `division_id` | `divisionId` | `int` |  |
| `league_id` | `leagueId` | `str` |  |

### `PlayerRating`

Held by [`LeaderboardPlayer`](#leaderboardplayer), [`PlayerArenaProfile`](#playerarenaprofile), [`PlayerProfile`](#playerprofile).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `player_rank_status` | `playerRankStatus` | [`PlayerRankStatus`](#playerrankstatus) or `None` |  |
| `player_skill_rating` | `playerSkillRating` | [`PlayerSkillRating`](#playerskillrating) or `None` |  |

### `PlayerSkillRating`

Held by [`PlayerRating`](#playerrating).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `skill_rating` | `skillRating` | `int` |  |

### `PlayerTitle`

Held by [`PlayerProfile`](#playerprofile).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |

### `PlayerTitleDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `desc_key` | `descKey` | `str` |  |
| `hidden` | `hidden` | `bool` |  |
| `id` | `id` | `str` |  |
| `name_key` | `nameKey` | `str` |  |
| `obtainable` | `obtainable` | `bool` |  |
| `short_desc_key` | `shortDescKey` | `str` |  |

### `PointAtElement`

Held by [`ContextualMessage`](#contextualmessage).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `bartender_texture` | `bartenderTexture` | `str` |  |
| `clamp` | `clamp` | `bool` |  |
| `delay_seconds` | `delaySeconds` | `float` |  |
| `element_id` | `elementId` | `str` |  |
| `image_height` | `imageHeight` | `int` |  |
| `image_offset_x` | `imageOffsetX` | `int` |  |
| `image_offset_y` | `imageOffsetY` | `int` |  |
| `image_source` | `imageSource` | `str` |  |
| `image_width` | `imageWidth` | `int` |  |
| `offset_x` | `offsetX` | `int` |  |
| `offset_y` | `offsetY` | `int` |  |
| `pointer_type` | `pointerType` | `int` | enum `PointerType` |
| `rotation` | `rotation` | `float` |  |
| `rotation_behavior` | `rotationBehavior` | `int` | enum `PointAtRotationBehavior` |
| `scrim_blocking` | `scrimBlocking` | `bool` |  |
| `scrim_visible` | `scrimVisible` | `bool` |  |
| `show_arrow` | `showArrow` | `bool` |  |
| `show_bartender` | `showBartender` | `bool` |  |
| `show_highlight` | `showHighlight` | `bool` |  |
| `show_text` | `showText` | `bool` |  |
| `tap_dismiss` | `tapDismiss` | `bool` |  |
| `text_offset_anchor` | `textOffsetAnchor` | `str` |  |
| `text_offset_x` | `textOffsetX` | `int` |  |
| `text_offset_y` | `textOffsetY` | `int` |  |
| `update` | `update` | `bool` |  |

### `Position`

Held by [`CampaignNodeMission`](#campaignnodemission), [`WarNodeDef`](#warnodedef).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `x` | `x` | `str` |  |
| `y` | `y` | `str` |  |
| `z` | `z` | `str` |  |

### `PowerUpBundle`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `auto_select_tier` | `autoSelectTier` | `bool` |  |
| `id` | `id` | `str` |  |
| `target_gear_tier` | `targetGearTier` | `int` | enum `UnitTier` |
| `target_level` | `targetLevel` | `int` |  |

### `QuestBlockDefinition`

Held by [`CharacterQuestLine`](#characterquestline), [`EpisodeDefinition`](#episodedefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `headline_quest_complete_requirement` | `headlineQuestCompleteRequirement` | `int` |  |
| `headline_reward` | `headlineReward` | [`BucketItem`](#bucketitem) or `None` |  |
| `id` | `id` | `str` |  |
| `quest_preview` | `questPreview` | `list` of [`QuestPreview`](#questpreview) |  |
| `title` | `title` | `str` |  |

### `QuestPreview`

Held by [`QuestBlockDefinition`](#questblockdefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `challenge_id` | `challengeId` | `str` |  |
| `unlock_time` | `unlockTime` | `str` | int64 |

### `RaidAbilityOverride`

Held by [`RaidModifier`](#raidmodifier).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `ability_id` | `abilityId` | `str` |  |
| `icon` | `icon` | `str` |  |
| `loc_key` | `locKey` | `str` |  |
| `target_rule_id` | `targetRuleId` | `str` |  |

### `RaidBlackboardPointSource`

Held by [`RaidPointsStructure`](#raidpointsstructure).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `loc_key` | `locKey` | `str` |  |

### `RaidMember`

Held by [`GuildRaidResult`](#guildraidresult), [`GuildRaidStatus`](#guildraidstatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `member_attempt` | `memberAttempt` | `int` |  |
| `member_progress` | `memberProgress` | `str` | int64 |
| `member_rank` | `memberRank` | `int` |  |
| `player_id` | `playerId` | `str` |  |

### `RaidModifier`

Held by [`RaidPointsStructure`](#raidpointsstructure).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `ability_override` | `abilityOverride` | `list` of [`RaidAbilityOverride`](#raidabilityoverride) |  |
| `desc_key` | `descKey` | `str` |  |
| `granted_ability` | `grantedAbility` | `list` of [`MissionGrantedAbility`](#missiongrantedability) |  |
| `override_relic_tier` | `overrideRelicTier` | `int` | enum `RelicTier` |
| `required_relic_tier` | `requiredRelicTier` | `int` | enum `RelicTier` |
| `required_unit_tier` | `requiredUnitTier` | `int` | enum `UnitTier` |
| `score_multiplier_unscaled` | `scoreMultiplierUnscaled` | `str` | int64 |

### `RaidPointsStructure`

Held by [`CampaignNodeMission`](#campaignnodemission).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `blackboard_point_source` | `blackboardPointSource` | `list` of [`RaidBlackboardPointSource`](#raidblackboardpointsource) |  |
| `modifier` | `modifier` | `list` of [`RaidModifier`](#raidmodifier) |  |

### `RankRewardPreview`

Held by [`CachedRaidRewards`](#cachedraidrewards), [`CampaignNodeMission`](#campaignnodemission), [`ColiseumBossRewardTableDefinition`](#coliseumbossrewardtabledefinition), [`ColiseumDefinition`](#coliseumdefinition), [`ConquestDifficulty`](#conquestdifficulty), [`EpisodeDefinition`](#episodedefinition), [`EraArenaDefinition`](#eraarenadefinition), [`EraDefinition`](#eradefinition) and 5 more.

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `detailed_reward` | `detailedReward` | `list` of [`BucketItem`](#bucketitem) |  |
| `primary_reward` | `primaryReward` | `list` of [`BucketItem`](#bucketitem) |  |
| `rank_end` | `rankEnd` | `int` |  |
| `rank_start` | `rankStart` | `int` |  |

### `Recipe`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `craft_requirement` | `craftRequirement` | [`Requirement`](#requirement) or `None` |  |
| `desc_key` | `descKey` | `str` |  |
| `id` | `id` | `str` |  |
| `ingredients` | `ingredients` | `list` of [`BucketItem`](#bucketitem) |  |
| `required_era_level` | `requiredEraLevel` | `int` |  |
| `result` | `result` | [`BucketItem`](#bucketitem) or `None` |  |
| `type` | `type` | `int` | enum `RecipeType` |
| `unlock_level` | `unlockLevel` | `int` |  |
| `view_requirement` | `viewRequirement` | [`Requirement`](#requirement) or `None` |  |

### `RecommendedSquad`

Held by [`GameData`](#gamedata), [`UnitDef`](#unitdef).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `action_link` | `actionLink` | [`ActionLink`](#actionlink) or `None` |  |
| `description_key` | `descriptionKey` | `str` |  |
| `hide_requirement` | `hideRequirement` | [`Requirement`](#requirement) or `None` |  |
| `id` | `id` | `str` |  |
| `name` | `name` | `str` |  |
| `show_requirement` | `showRequirement` | [`Requirement`](#requirement) or `None` |  |
| `thumbnail` | `thumbnail` | `str` |  |
| `unit_def_id` | `unitDefId` | `list` of `str` |  |

### `Relic`

Held by [`Unit`](#unit).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `current_tier` | `currentTier` | `int` | enum `RelicTier` |

### `RelicDefinition`

Held by [`UnitDef`](#unitdef).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `alignment_color_override` | `alignmentColorOverride` | `str` |  |
| `name_key` | `nameKey` | `str` |  |
| `relic_tier_definition_id` | `relicTierDefinitionId` | `list` of `str` |  |
| `texture` | `texture` | `str` |  |
| `upgrade_table_id` | `upgradeTableId` | `str` |  |

### `RelicTierDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `relic_stat_table` | `relicStatTable` | `str` |  |
| `stat` | `stat` | [`StatDef`](#statdef) or `None` |  |
| `tier` | `tier` | `int` | enum `RelicTier` |

### `RepeatableMilestone`

Held by [`EpisodeDefinition`](#episodedefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `point_interval` | `pointInterval` | `int` |  |
| `reward` | `reward` | [`BucketItem`](#bucketitem) or `None` |  |

### `Requirement`

Held by [`CalendarExpiry`](#calendarexpiry), [`Challenge`](#challenge), [`ContextualMessage`](#contextualmessage), [`EnergyRewardDefinition`](#energyrewarddefinition), [`GameData`](#gamedata), [`MissionGrantedAbility`](#missiongrantedability), [`Recipe`](#recipe), [`RecommendedSquad`](#recommendedsquad) and 1 more.

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `desc_key` | `descKey` | `str` |  |
| `eval_type` | `evalType` | `int` | enum `EvaluationType` |
| `id` | `id` | `str` |  |
| `requirement_item` | `requirementItem` | `list` of [`RequirementItem`](#requirementitem) |  |

### `RequirementItem`

Held by [`Requirement`](#requirement).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `date_param` | `dateParam` | `str` | int64 |
| `id` | `id` | `str` |  |
| `loc_key` | `locKey` | `str` |  |
| `negate` | `negate` | `bool` |  |
| `roster_unit_type` | `rosterUnitType` | `int` | enum `RosterUnitType` |
| `type` | `type` | `int` | enum `RequirementType` |
| `value` | `value` | `int` |  |

### `RoomData`

Held by [`Guild`](#guild).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `creation_time` | `creationTime` | `str` | int64 |
| `name` | `name` | `str` |  |
| `owner_id` | `ownerId` | `str` |  |
| `room_id` | `roomId` | `str` |  |
| `topic` | `topic` | `str` |  |
| `type` | `type` | `int` | enum `RoomType` |

### `SaveSquadConfig`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `desc_key` | `descKey` | `str` |  |
| `id` | `id` | `str` |  |
| `tournament_map_definition_id` | `tournamentMapDefinitionId` | `str` |  |

### `ScaleItemModifier`

Held by [`SystemModifier`](#systemmodifier).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `scale` | `scale` | `int` |  |
| `target` | `target` | `list` of [`ModifierItem`](#modifieritem) |  |

### `SeasonDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `division_skill_boundary` | `divisionSkillBoundary` | `list` of [`SeasonDivisionSkillBoundary`](#seasondivisionskillboundary) |  |
| `id` | `id` | `str` |  |
| `minimum_banner_season_reward_threshold` | `minimumBannerSeasonRewardThreshold` | `int` |  |
| `name_key` | `nameKey` | `str` |  |
| `season_division_reference` | `seasonDivisionReference` | `list` of [`SeasonDivisionReference`](#seasondivisionreference) |  |
| `season_league_reference` | `seasonLeagueReference` | `list` of [`SeasonLeagueReference`](#seasonleaguereference) |  |
| `season_reward_table_id` | `seasonRewardTableId` | `str` |  |

### `SeasonDivisionDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `int` |  |
| `min_power` | `minPower` | `int` |  |
| `name_key` | `nameKey` | `str` |  |

### `SeasonDivisionReference`

Held by [`SeasonDefinition`](#seasondefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `int` |  |

### `SeasonDivisionSkillBoundary`

Held by [`SeasonDefinition`](#seasondefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `division_id` | `divisionId` | `int` |  |
| `league_id` | `leagueId` | `str` |  |
| `min_skill` | `minSkill` | `int` |  |

### `SeasonLeagueDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `icon` | `icon` | `str` |  |
| `id` | `id` | `str` |  |
| `name_key` | `nameKey` | `str` |  |
| `portrait_frame` | `portraitFrame` | `str` |  |
| `rank` | `rank` | `int` |  |
| `sprite` | `sprite` | `str` |  |

### `SeasonLeagueReference`

Held by [`SeasonDefinition`](#seasondefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `definition_id` | `definitionId` | `str` |  |
| `promote_condition` | `promoteCondition` | `int` |  |
| `promote_condition_table` | `promoteConditionTable` | `str` |  |
| `promote_system` | `promoteSystem` | `int` | enum `SeasonLeaguePromoteSystem` |
| `reward_preview` | `rewardPreview` | `list` of [`LeagueDivisionRewardPreview`](#leaguedivisionrewardpreview) |  |

### `SeasonRewardTable`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `row` | `row` | `list` of [`SeasonRewardTableRow`](#seasonrewardtablerow) |  |

### `SeasonRewardTableKey`

Held by [`SeasonRewardTableRow`](#seasonrewardtablerow).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `division` | `division` | `int` |  |
| `league` | `league` | `int` |  |
| `rank` | `rank` | `int` |  |

### `SeasonRewardTableRow`

Held by [`SeasonRewardTable`](#seasonrewardtable).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `detailed_reward` | `detailedReward` | `list` of [`BucketItem`](#bucketitem) |  |
| `key` | `key` | [`SeasonRewardTableKey`](#seasonrewardtablekey) or `None` |  |
| `primary_reward` | `primaryReward` | `list` of [`BucketItem`](#bucketitem) |  |

### `SeasonStatus`

Held by [`GuildMember`](#guildmember), [`PlayerProfile`](#playerprofile).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `division` | `division` | `int` |  |
| `end_time` | `endTime` | `str` | int64 |
| `event_instance_id` | `eventInstanceId` | `str` |  |
| `join_time` | `joinTime` | `str` | int64 |
| `league` | `league` | `str` |  |
| `losses` | `losses` | `int` |  |
| `rank` | `rank` | `int` |  |
| `remove` | `remove` | `bool` |  |
| `season_id` | `seasonId` | `str` |  |
| `season_points` | `seasonPoints` | `int` |  |
| `wins` | `wins` | `int` |  |

### `SegmentedContent`

Held by [`SegmentedContentResponse`](#segmentedcontentresponse).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `segments` | `segments` | `list` of [`ContentSegment`](#contentsegment) |  |

### `SegmentedContentResponse`

The `/getSegmentedContent` response.

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `content` | `content` | [`SegmentedContent`](#segmentedcontent) or `None` |  |

### `ServerProperty`

Held by [`GameMetadata`](#gamemetadata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `key` | `key` | `str` |  |
| `value` | `value` | `str` |  |

### `Skill`

Held by [`Unit`](#unit), [`UnitBattleStat`](#unitbattlestat).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `tier` | `tier` | `int` |  |

### `SkillDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `ability_reference` | `abilityReference` | `str` |  |
| `icon_key` | `iconKey` | `str` |  |
| `id` | `id` | `str` |  |
| `is_zeta` | `isZeta` | `bool` |  |
| `name_key` | `nameKey` | `str` |  |
| `omicron_mode` | `omicronMode` | `int` | enum `OmicronMode` |
| `skill_type` | `skillType` | `int` | enum `SkillType` |
| `tier` | `tier` | `list` of [`SkillTierDefinition`](#skilltierdefinition) |  |

### `SkillDefinitionReference`

Held by [`CrewMember`](#crewmember), [`UnitDef`](#unitdef).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `required_rarity` | `requiredRarity` | `int` | enum `Rarity` |
| `required_relic_tier` | `requiredRelicTier` | `int` | enum `RelicTier` |
| `required_tier` | `requiredTier` | `int` | enum `UnitTier` |
| `skill_id` | `skillId` | `str` |  |

### `SkillTierDefinition`

Held by [`SkillDefinition`](#skilldefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `is_omicron_tier` | `isOmicronTier` | `bool` |  |
| `is_zeta_tier` | `isZetaTier` | `bool` |  |
| `power_override_tag` | `powerOverrideTag` | `str` |  |
| `recipe_id` | `recipeId` | `str` |  |
| `required_unit_level` | `requiredUnitLevel` | `int` |  |
| `required_unit_rarity` | `requiredUnitRarity` | `int` | enum `Rarity` |
| `required_unit_relic_tier` | `requiredUnitRelicTier` | `int` | enum `RelicTier` |
| `required_unit_tier` | `requiredUnitTier` | `int` | enum `UnitTier` |

### `SkillUpgrade`

Held by [`UnitUpgrade`](#unitupgrade).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `tier` | `tier` | `int` |  |
| `unlocked` | `unlocked` | `bool` |  |

### `SocialStatus`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `chat_icons` | `chatIcons` | `list` of [`SocialStatusIcon`](#socialstatusicon) |  |
| `chat_portraits` | `chatPortraits` | `list` of [`SocialStatusPortrait`](#socialstatusportrait) |  |
| `chat_titles` | `chatTitles` | `list` of [`SocialStatusTitle`](#socialstatustitle) |  |
| `guild_color` | `guildColor` | `list` of [`SocialStatusGuildBannerColor`](#socialstatusguildbannercolor) |  |
| `guild_logo` | `guildLogo` | `list` of [`SocialStatusGuildBannerLogo`](#socialstatusguildbannerlogo) |  |

### `SocialStatusGuildBannerColor`

Held by [`SocialStatus`](#socialstatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `guild_banner_color_id` | `guildBannerColorId` | `str` |  |
| `id` | `id` | `int` |  |

### `SocialStatusGuildBannerLogo`

Held by [`SocialStatus`](#socialstatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `guild_banner_logo_id` | `guildBannerLogoId` | `str` |  |
| `id` | `id` | `int` |  |

### `SocialStatusIcon`

Held by [`SocialStatus`](#socialstatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `int` |  |
| `texture` | `texture` | `str` |  |

### `SocialStatusPortrait`

Held by [`SocialStatus`](#socialstatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `int` |  |
| `player_portrait_id` | `playerPortraitId` | `str` |  |

### `SocialStatusTitle`

Held by [`SocialStatus`](#socialstatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `int` |  |
| `player_title_id` | `playerTitleId` | `str` |  |

### `Squad`

Held by [`EraArenaPlayerProfile`](#eraarenaplayerprofile), [`ForcedPlayerSquad`](#forcedplayersquad), [`PlayerPvpProfile`](#playerpvpprofile), [`TerritoryWarSquad`](#territorywarsquad).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `cell` | `cell` | `list` of [`SquadCell`](#squadcell) |  |
| `datacron` | `datacron` | [`DatacronBattleStat`](#datacronbattlestat) or `None` |  |
| `expire_time` | `expireTime` | `str` | int64 |
| `last_save_time` | `lastSaveTime` | `str` | int64 |
| `squad_type` | `squadType` | `int` | enum `SquadType` |
| `support_inherit_from_definition_id` | `supportInheritFromDefinitionId` | `str` |  |
| `targeting_set_id` | `targetingSetId` | `str` |  |
| `targeting_tactic` | `targetingTactic` | `int` | enum `BattleTargetingTactic` |

### `SquadCell`

Held by [`Squad`](#squad).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `cell_index` | `cellIndex` | `int` |  |
| `crew_battle_stat` | `crewBattleStat` | `list` of [`UnitBattleStat`](#unitbattlestat) |  |
| `forced_unit_era_level` | `forcedUnitEraLevel` | `int` |  |
| `inherit_from_definition_id` | `inheritFromDefinitionId` | `str` |  |
| `message_reticle` | `messageReticle` | `str` |  |
| `overkill_item` | `overkillItem` | `bool` |  |
| `progress_item` | `progressItem` | `bool` |  |
| `selectable` | `selectable` | `bool` |  |
| `squad_unit_type` | `squadUnitType` | `int` | enum `SquadUnitType` |
| `unit_battle_stat` | `unitBattleStat` | [`UnitBattleStat`](#unitbattlestat) or `None` |  |
| `unit_def_id` | `unitDefId` | `str` |  |
| `unit_id` | `unitId` | `str` |  |
| `unit_state` | `unitState` | [`BattleUnitState`](#battleunitstate) or `None` |  |

### `StarterGuildDef`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `allowed_raid_campaign_id` | `allowedRaidCampaignId` | `list` of `str` |  |
| `allowed_raid_id` | `allowedRaidId` | `list` of `str` |  |
| `banner_color_id` | `bannerColorId` | `str` |  |
| `banner_logo_id` | `bannerLogoId` | `str` |  |
| `external_message_key` | `externalMessageKey` | `str` |  |
| `guild_type` | `guildType` | `str` |  |
| `message_key` | `messageKey` | `str` |  |
| `name_key` | `nameKey` | `str` |  |
| `sub_name_key` | `subNameKey` | `str` |  |

### `Stat`

Held by [`StatDef`](#statdef), [`StatModSetBonus`](#statmodsetbonus), [`StatModStat`](#statmodstat), [`TargetedStat`](#targetedstat), [`UnitBattleStat`](#unitbattlestat).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `scalar` | `scalar` | `str` | int64 |
| `stat_value_decimal` | `statValueDecimal` | `str` | int64 |
| `ui_display_override_value` | `uiDisplayOverrideValue` | `str` | int64 |
| `unit_stat_id` | `unitStatId` | `int` | enum `UnitStat` |
| `unscaled_decimal_value` | `unscaledDecimalValue` | `str` | int64 |

### `StatDef`

Held by [`EquipmentDef`](#equipmentdef), [`RelicTierDefinition`](#relictierdefinition), [`StatProgression`](#statprogression), [`Unit`](#unit), [`UnitBattleStat`](#unitbattlestat), [`UnitDef`](#unitdef), [`UnitTierDef`](#unittierdef).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `stat` | `stat` | `list` of [`Stat`](#stat) |  |

### `StatMod`

Held by [`BucketItem`](#bucketitem), [`Unit`](#unit), [`UnitBattleStat`](#unitbattlestat).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `bonus_quantity` | `bonusQuantity` | `int` |  |
| `converted_item` | `convertedItem` | [`BucketItem`](#bucketitem) or `None` |  |
| `definition_id` | `definitionId` | `str` |  |
| `id` | `id` | `str` |  |
| `level` | `level` | `int` |  |
| `level_cost` | `levelCost` | [`CurrencyItem`](#currencyitem) or `None` |  |
| `locked` | `locked` | `bool` |  |
| `primary_stat` | `primaryStat` | [`StatModStat`](#statmodstat) or `None` |  |
| `remove_cost` | `removeCost` | [`CurrencyItem`](#currencyitem) or `None` |  |
| `rerolled_count` | `rerolledCount` | `int` |  |
| `secondary_stat` | `secondaryStat` | `list` of [`StatModStat`](#statmodstat) |  |
| `sell_value` | `sellValue` | [`CurrencyItem`](#currencyitem) or `None` |  |
| `tier` | `tier` | `int` | enum `StatModTier` |
| `xp` | `xp` | `int` |  |

### `StatModDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `action_link_lookup` | `actionLinkLookup` | `list` of [`LookupActionLink`](#lookupactionlink) |  |
| `desc_key` | `descKey` | `str` |  |
| `id` | `id` | `str` |  |
| `level_table_id` | `levelTableId` | `str` |  |
| `mission_lookup` | `missionLookup` | `list` of [`LookupMission`](#lookupmission) |  |
| `name_key` | `nameKey` | `str` |  |
| `overclock_recipe_table_id` | `overclockRecipeTableId` | `str` |  |
| `promotion_id` | `promotionId` | `str` |  |
| `promotion_recipe_id` | `promotionRecipeId` | `str` |  |
| `raid_immediate_lookup` | `raidImmediateLookup` | `list` of [`LookupMission`](#lookupmission) |  |
| `raid_lookup` | `raidLookup` | `list` of [`LookupMission`](#lookupmission) |  |
| `rarity` | `rarity` | `int` | enum `Rarity` |
| `reroll_cap_table_id` | `rerollCapTableId` | `str` |  |
| `set_id` | `setId` | `str` |  |
| `slot` | `slot` | `int` | enum `StatModSlot` |
| `tier_up_recipe_table_id` | `tierUpRecipeTableId` | `str` |  |

### `StatModSetBonus`

Held by [`StatModSetDefinition`](#statmodsetdefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `ability_id` | `abilityId` | `list` of `str` |  |
| `stat` | `stat` | [`Stat`](#stat) or `None` |  |

### `StatModSetDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `complete_bonus` | `completeBonus` | [`StatModSetBonus`](#statmodsetbonus) or `None` |  |
| `icon` | `icon` | `str` |  |
| `id` | `id` | `str` |  |
| `max_level_bonus` | `maxLevelBonus` | [`StatModSetBonus`](#statmodsetbonus) or `None` |  |
| `name` | `name` | `str` |  |
| `overclock_bonus` | `overclockBonus` | [`StatModSetBonus`](#statmodsetbonus) or `None` |  |
| `set_count` | `setCount` | `int` |  |

### `StatModStat`

Held by [`StatMod`](#statmod).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `roll` | `roll` | `list` of `str` |  |
| `stat` | `stat` | [`Stat`](#stat) or `None` |  |
| `stat_roller_bounds_max` | `statRollerBoundsMax` | `str` | int64 |
| `stat_roller_bounds_min` | `statRollerBoundsMin` | `str` | int64 |
| `stat_rolls` | `statRolls` | `int` |  |
| `unscaled_roll_value` | `unscaledRollValue` | `list` of `str` | int64 |

### `StatProgression`

Held by [`GameData`](#gamedata), [`OverchargeStatGroupTier`](#overchargestatgrouptier).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `operation` | `operation` | `int` | enum `OperationType` |
| `stat` | `stat` | [`StatDef`](#statdef) or `None` |  |

### `StatValueRange`

Held by [`EffectTarget`](#effecttarget).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `battle_stat` | `battleStat` | `int` | enum `BattleUnitStateStat` |
| `max` | `max` | [`StatValueRangeNumber`](#statvaluerangenumber) or `None` |  |
| `min` | `min` | [`StatValueRangeNumber`](#statvaluerangenumber) or `None` |  |
| `stat` | `stat` | `int` | enum `UnitStat` |

### `StatValueRangeNumber`

Held by [`StatValueRange`](#statvaluerange).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `inclusive` | `inclusive` | `bool` |  |
| `value` | `value` | `int` |  |

### `StorePromoDialog`

Held by [`ContextualMessage`](#contextualmessage).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `button_key` | `buttonKey` | `str` |  |
| `description_texture` | `descriptionTexture` | `str` |  |
| `show_price` | `showPrice` | `bool` |  |
| `store_item_id` | `storeItemId` | `str` |  |

### `SummonStatTable`

Held by [`UnitDef`](#unitdef).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `rarity` | `rarity` | `int` | enum `Rarity` |
| `stat_table` | `statTable` | `str` |  |

### `SystemModifier`

Held by [`GameEventInstance`](#gameeventinstance).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `action_link` | `actionLink` | [`ActionLink`](#actionlink) or `None` |  |
| `additional_item_modifier` | `additionalItemModifier` | [`AdditionalItemModifier`](#additionalitemmodifier) or `None` |  |
| `desc_key` | `descKey` | `str` |  |
| `id` | `id` | `str` |  |
| `location` | `location` | `list` of [`ModifierLocation`](#modifierlocation) |  |
| `scale_item_modifier` | `scaleItemModifier` | [`ScaleItemModifier`](#scaleitemmodifier) or `None` |  |

### `Table`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `row` | `row` | `list` of [`TableRow`](#tablerow) |  |

### `TableRow`

Held by [`Table`](#table).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `key` | `key` | `str` |  |
| `value` | `value` | `str` |  |

### `TagTier`

Held by [`UnitUpgrade`](#unitupgrade).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `tag` | `tag` | `str` |  |
| `tier` | `tier` | `int` |  |

### `TargetedStat`

Held by [`ArtifactDefinition`](#artifactdefinition), [`ConsumableDefinition`](#consumabledefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `stat` | `stat` | [`Stat`](#stat) or `None` |  |
| `target_rule_id` | `targetRuleId` | `str` |  |

### `TargetingSet`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `weight` | `weight` | `list` of [`TargetingWeight`](#targetingweight) |  |

### `TargetingWeight`

Held by [`TargetingSet`](#targetingset).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `param` | `param` | `str` |  |
| `type` | `type` | `str` |  |
| `value_decimal` | `valueDecimal` | `int` |  |

### `TerritoryBattleConflictZoneDefinition`

Held by [`TerritoryBattleDefinition`](#territorybattledefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `alternate_chase_icon` | `alternateChaseIcon` | `bool` |  |
| `combat_type` | `combatType` | `int` | enum `CombatType` |
| `conflict_image` | `conflictImage` | `str` |  |
| `flip_chase_icon_x` | `flipChaseIconX` | `bool` |  |
| `flip_chase_icon_y` | `flipChaseIconY` | `bool` |  |
| `force_alignment` | `forceAlignment` | `int` | enum `ForceAlignment` |
| `is_bonus` | `isBonus` | `bool` |  |
| `is_newest_bonus_zone` | `isNewestBonusZone` | `bool` |  |
| `territory_battle_zone_unit_type` | `territoryBattleZoneUnitType` | `int` | enum `TerritoryBattleZoneUnitType` |
| `victory_point_rewards` | `victoryPointRewards` | `list` of [`TerritoryRewardBracket`](#territoryrewardbracket) |  |
| `zone_definition` | `zoneDefinition` | [`TerritoryZoneDefinition`](#territoryzonedefinition) or `None` |  |

### `TerritoryBattleDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `bonus_zone_definition` | `bonusZoneDefinition` | `list` of [`TerritoryBonusZoneDefinition`](#territorybonuszonedefinition) |  |
| `command_notification_cooldown_duration` | `commandNotificationCooldownDuration` | `int` |  |
| `conflict_zone_definition` | `conflictZoneDefinition` | `list` of [`TerritoryBattleConflictZoneDefinition`](#territorybattleconflictzonedefinition) |  |
| `covert_zone_definition` | `covertZoneDefinition` | `list` of [`TerritoryCovertZoneDefinition`](#territorycovertzonedefinition) |  |
| `description_key` | `descriptionKey` | `str` |  |
| `detail_image` | `detailImage` | `str` |  |
| `dynamic_description` | `dynamicDescription` | `list` of [`DynamicDescription`](#dynamicdescription) |  |
| `environment_name_key` | `environmentNameKey` | `str` |  |
| `environment_prefab` | `environmentPrefab` | `str` |  |
| `force_alignment` | `forceAlignment` | `int` | enum `ForceAlignment` |
| `granted_abilities` | `grantedAbilities` | `list` of [`MissionGrantedAbility`](#missiongrantedability) |  |
| `icon_prefab` | `iconPrefab` | `str` |  |
| `id` | `id` | `str` |  |
| `info_image` | `infoImage` | `str` |  |
| `local_notifications` | `localNotifications` | `list` of [`TerritoryLocalNote`](#territorylocalnote) |  |
| `min_member_level_for_commanding_guild` | `minMemberLevelForCommandingGuild` | `int` | enum `GuildMemberLevel` |
| `minimap_prefab` | `minimapPrefab` | `str` |  |
| `name_key` | `nameKey` | `str` |  |
| `prefab_name` | `prefabName` | `str` |  |
| `rank_reward_preview` | `rankRewardPreview` | `list` of [`RankRewardPreview`](#rankrewardpreview) |  |
| `recon_zone_definition` | `reconZoneDefinition` | `list` of [`TerritoryReconZoneDefinition`](#territoryreconzonedefinition) |  |
| `round_count` | `roundCount` | `int` |  |
| `round_duration` | `roundDuration` | `str` | int64 |
| `round_tally_duration` | `roundTallyDuration` | `int` |  |
| `search_image` | `searchImage` | `str` |  |
| `stat_category` | `statCategory` | `list` of [`TerritoryMapStatCategory`](#territorymapstatcategory) |  |
| `strike_zone_definition` | `strikeZoneDefinition` | `list` of [`TerritoryStrikeZoneDefinition`](#territorystrikezonedefinition) |  |
| `territory_battle_version_3` | `territoryBattleVersion_3` | `bool` |  |
| `territory_category` | `territoryCategory` | `str` |  |

### `TerritoryBattlePlayerStatus`

Held by [`TerritoryBattleStatus`](#territorybattlestatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `datacron_status` | `datacronStatus` | `list` of [`TerritoryPlayerDatacronStatus`](#territoryplayerdatacronstatus) |  |
| `unit_status` | `unitStatus` | `list` of [`TerritoryPlayerUnitStatus`](#territoryplayerunitstatus) |  |
| `zone_status` | `zoneStatus` | `list` of [`TerritoryPlayerZoneStatus`](#territoryplayerzonestatus) |  |

### `TerritoryBattleResult`

Held by [`Guild`](#guild).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `definition_id` | `definitionId` | `str` |  |
| `end_time` | `endTime` | `str` | int64 |
| `final_stat` | `finalStat` | `list` of [`TerritoryMapStat`](#territorymapstat) |  |
| `instance_id` | `instanceId` | `str` |  |
| `start_time` | `startTime` | `str` | int64 |
| `total_stars` | `totalStars` | `str` | int64 |

### `TerritoryBattleStatus`

Held by [`Guild`](#guild).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `channel_id` | `channelId` | `str` |  |
| `conflict_zone_status` | `conflictZoneStatus` | `list` of [`TerritoryConflictZoneStatus`](#territoryconflictzonestatus) |  |
| `covert_zone_status` | `covertZoneStatus` | `list` of [`TerritoryCovertZoneStatus`](#territorycovertzonestatus) |  |
| `current_round` | `currentRound` | `int` |  |
| `current_round_end_time` | `currentRoundEndTime` | `str` | int64 |
| `current_stat` | `currentStat` | `list` of [`TerritoryMapStat`](#territorymapstat) |  |
| `definition_id` | `definitionId` | `str` |  |
| `instance_id` | `instanceId` | `str` |  |
| `last_command_notification_time` | `lastCommandNotificationTime` | `str` | int64 |
| `map_completed_early` | `mapCompletedEarly` | `bool` |  |
| `player_status` | `playerStatus` | [`TerritoryBattlePlayerStatus`](#territorybattleplayerstatus) or `None` |  |
| `recon_zone_status` | `reconZoneStatus` | `list` of [`TerritoryReconZoneStatus`](#territoryreconzonestatus) |  |
| `selected` | `selected` | `bool` |  |
| `strike_zone_status` | `strikeZoneStatus` | `list` of [`TerritoryStrikeZoneStatus`](#territorystrikezonestatus) |  |

### `TerritoryBonusZoneDefinition`

Held by [`TerritoryBattleDefinition`](#territorybattledefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `linked_bonus_conflict_id` | `linkedBonusConflictId` | `str` |  |
| `zone_definition` | `zoneDefinition` | [`TerritoryZoneDefinition`](#territoryzonedefinition) or `None` |  |

### `TerritoryConflictZoneStatus`

Held by [`TerritoryBattleStatus`](#territorybattlestatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `zone_status` | `zoneStatus` | [`TerritoryZoneStatus`](#territoryzonestatus) or `None` |  |

### `TerritoryCovertZoneDefinition`

Held by [`TerritoryBattleDefinition`](#territorybattledefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `campaign_element_identifier` | `campaignElementIdentifier` | [`CampaignElementIdentifier`](#campaignelementidentifier) or `None` |  |
| `combat_type` | `combatType` | `int` | enum `CombatType` |
| `disable_reward_on_map` | `disableRewardOnMap` | `bool` |  |
| `victory_reward` | `victoryReward` | `list` of [`BucketItem`](#bucketitem) |  |
| `zone_definition` | `zoneDefinition` | [`TerritoryZoneDefinition`](#territoryzonedefinition) or `None` |  |

### `TerritoryCovertZoneStatus`

Held by [`TerritoryBattleStatus`](#territorybattlestatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `players_participated` | `playersParticipated` | `int` |  |
| `successful_attempts` | `successfulAttempts` | `int` |  |
| `zone_status` | `zoneStatus` | [`TerritoryZoneStatus`](#territoryzonestatus) or `None` |  |

### `TerritoryGuildProfile`

Held by [`TerritoryWarGuildStatus`](#territorywarguildstatus), [`TerritoryWarResult`](#territorywarresult).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `banner_color_id` | `bannerColorId` | `str` |  |
| `banner_logo_id` | `bannerLogoId` | `str` |  |
| `guild_galactic_power` | `guildGalacticPower` | `str` | int64 |
| `id` | `id` | `str` |  |
| `logo_background` | `logoBackground` | `str` |  |
| `name` | `name` | `str` |  |

### `TerritoryLocalNote`

Held by [`TerritoryBattleDefinition`](#territorybattledefinition), [`TerritoryTournamentDefinition`](#territorytournamentdefinition), [`TerritoryWarDefinition`](#territorywardefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `final_match_only` | `finalMatchOnly` | `bool` |  |
| `message_key` | `messageKey` | `str` |  |
| `opted_in` | `optedIn` | `bool` |  |
| `per_sub_phase_round_end` | `perSubPhaseRoundEnd` | `bool` |  |
| `phase` | `phase` | `int` | enum `TerritoryMapPhase` |
| `phase_time_offset_seconds` | `phaseTimeOffsetSeconds` | `int` |  |
| `title_key` | `titleKey` | `str` |  |

### `TerritoryMapStat`

Held by [`TerritoryBattleResult`](#territorybattleresult), [`TerritoryBattleStatus`](#territorybattlestatus), [`TerritoryWarStatus`](#territorywarstatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `map_stat_id` | `mapStatId` | `str` |  |
| `player_stat` | `playerStat` | `list` of [`TerritoryPlayerStat`](#territoryplayerstat) |  |

### `TerritoryMapStatCategory`

Held by [`TerritoryBattleDefinition`](#territorybattledefinition), [`TerritoryWarDefinition`](#territorywardefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `name_key` | `nameKey` | `str` |  |

### `TerritoryPlayerDatacronStatus`

Held by [`TerritoryBattlePlayerStatus`](#territorybattleplayerstatus), [`TerritoryWarPlayerStatus`](#territorywarplayerstatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `datacron_id` | `datacronId` | `str` |  |
| `deployed_zone_id` | `deployedZoneId` | `str` |  |

### `TerritoryPlayerStat`

Held by [`TerritoryMapStat`](#territorymapstat).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `covert_zone_result` | `covertZoneResult` | `list` of [`TerritoryStatCovertZoneResult`](#territorystatcovertzoneresult) |  |
| `member_id` | `memberId` | `str` |  |
| `score` | `score` | `str` | int64 |

### `TerritoryPlayerUnitStatus`

Held by [`TerritoryBattlePlayerStatus`](#territorybattleplayerstatus), [`TerritoryWarPlayerStatus`](#territorywarplayerstatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `deployed_zone_id` | `deployedZoneId` | `str` |  |
| `unit_id` | `unitId` | `str` |  |

### `TerritoryPlayerZoneStatus`

Held by [`TerritoryBattlePlayerStatus`](#territorybattleplayerstatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `attempt` | `attempt` | `int` |  |
| `zone_id` | `zoneId` | `str` |  |

### `TerritoryReconPlatoonDefinition`

Held by [`TerritoryReconZoneDefinition`](#territoryreconzonedefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `name_key` | `nameKey` | `str` |  |
| `reward` | `reward` | [`TerritoryReward`](#territoryreward) or `None` |  |
| `squad` | `squad` | `list` of [`TerritoryReconSquadDefinition`](#territoryreconsquaddefinition) |  |

### `TerritoryReconSquadDefinition`

Held by [`TerritoryReconPlatoonDefinition`](#territoryreconplatoondefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `name_key` | `nameKey` | `str` |  |

### `TerritoryReconZoneDefinition`

Held by [`TerritoryBattleDefinition`](#territorybattledefinition), [`TerritoryWarDefinition`](#territorywardefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `ability_image` | `abilityImage` | `str` |  |
| `ability_long_desc_key` | `abilityLongDescKey` | `str` |  |
| `ability_short_desc_key` | `abilityShortDescKey` | `str` |  |
| `combat_type` | `combatType` | `int` | enum `CombatType` |
| `goal_desc_key` | `goalDescKey` | `str` |  |
| `goal_image` | `goalImage` | `str` |  |
| `granted_abilities` | `grantedAbilities` | `list` of [`MissionGrantedAbility`](#missiongrantedability) |  |
| `platoon_definition` | `platoonDefinition` | `list` of [`TerritoryReconPlatoonDefinition`](#territoryreconplatoondefinition) |  |
| `reward_desc_key` | `rewardDescKey` | `str` |  |
| `strategic_abilities` | `strategicAbilities` | `list` of [`MissionGrantedAbility`](#missiongrantedability) |  |
| `sub_title_key` | `subTitleKey` | `str` |  |
| `territory_battle_zone_unit_type` | `territoryBattleZoneUnitType` | `int` | enum `TerritoryBattleZoneUnitType` |
| `unit_rarity` | `unitRarity` | `int` | enum `Rarity` |
| `unit_relic_tier` | `unitRelicTier` | `int` | enum `RelicTier` |
| `zone_definition` | `zoneDefinition` | [`TerritoryZoneDefinition`](#territoryzonedefinition) or `None` |  |

### `TerritoryReconZonePlatoon`

Held by [`TerritoryReconZoneStatus`](#territoryreconzonestatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `squad` | `squad` | `list` of [`TerritoryReconZoneSquad`](#territoryreconzonesquad) |  |

### `TerritoryReconZoneSquad`

Held by [`TerritoryReconZonePlatoon`](#territoryreconzoneplatoon).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `unit` | `unit` | `list` of [`TerritoryReconZoneUnit`](#territoryreconzoneunit) |  |

### `TerritoryReconZoneStatus`

Held by [`TerritoryBattleStatus`](#territorybattlestatus), [`TerritoryWarGuildStatus`](#territorywarguildstatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `platoon` | `platoon` | `list` of [`TerritoryReconZonePlatoon`](#territoryreconzoneplatoon) |  |
| `zone_status` | `zoneStatus` | [`TerritoryZoneStatus`](#territoryzonestatus) or `None` |  |

### `TerritoryReconZoneUnit`

Held by [`TerritoryReconZoneSquad`](#territoryreconzonesquad).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `level` | `level` | `int` |  |
| `member_id` | `memberId` | `str` |  |
| `tier` | `tier` | `int` | enum `UnitTier` |
| `unit_identifier` | `unitIdentifier` | `str` |  |
| `unit_relic_tier` | `unitRelicTier` | `int` | enum `RelicTier` |

### `TerritoryReward`

Held by [`GraduatingTerritoryReward`](#graduatingterritoryreward), [`TerritoryReconPlatoonDefinition`](#territoryreconplatoondefinition), [`TerritoryRewardBracket`](#territoryrewardbracket), [`TerritoryWarConflictZoneDefinition`](#territorywarconflictzonedefinition), [`TerritoryWarPointStructure`](#territorywarpointstructure).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `reward_id` | `rewardId` | `str` |  |
| `type` | `type` | `int` | enum `TerritoryRewardType` |
| `value` | `value` | `str` | int64 |

### `TerritoryRewardBracket`

Held by [`TerritoryBattleConflictZoneDefinition`](#territorybattleconflictzonedefinition), [`TerritoryTournamentConflictZoneDefinition`](#territorytournamentconflictzonedefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `galactic_score_requirement` | `galacticScoreRequirement` | `str` | int64 |
| `reward` | `reward` | [`TerritoryReward`](#territoryreward) or `None` |  |
| `victory_point_reward` | `victoryPointReward` | `int` |  |

### `TerritoryStatCovertZoneResult`

Held by [`TerritoryPlayerStat`](#territoryplayerstat).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `covert_zone_id` | `covertZoneId` | `str` |  |
| `result` | `result` | `int` | enum `TerritoryCovertMissionResult` |

### `TerritoryStrikeZoneDefinition`

Held by [`TerritoryBattleDefinition`](#territorybattledefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `campaign_element_identifier` | `campaignElementIdentifier` | [`CampaignElementIdentifier`](#campaignelementidentifier) or `None` |  |
| `combat_type` | `combatType` | `int` | enum `CombatType` |
| `encounter_reward_table_id` | `encounterRewardTableId` | `str` |  |
| `zone_definition` | `zoneDefinition` | [`TerritoryZoneDefinition`](#territoryzonedefinition) or `None` |  |

### `TerritoryStrikeZoneStatus`

Held by [`TerritoryBattleStatus`](#territorybattlestatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `players_participated` | `playersParticipated` | `int` |  |
| `zone_status` | `zoneStatus` | [`TerritoryZoneStatus`](#territoryzonestatus) or `None` |  |

### `TerritoryTournamentConflictZoneDefinition`

Held by [`TerritoryTournamentDefinition`](#territorytournamentdefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `combat_type` | `combatType` | `int` | enum `CombatType` |
| `victory_point_rewards` | `victoryPointRewards` | `list` of [`TerritoryRewardBracket`](#territoryrewardbracket) |  |
| `zone_definition` | `zoneDefinition` | [`TerritoryZoneDefinition`](#territoryzonedefinition) or `None` |  |

### `TerritoryTournamentDailyRewardTable`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `row` | `row` | `list` of [`TerritoryTournamentDailyRewardTableRow`](#territorytournamentdailyrewardtablerow) |  |

### `TerritoryTournamentDailyRewardTableRow`

Held by [`TerritoryTournamentDailyRewardTable`](#territorytournamentdailyrewardtable).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `detailed_reward` | `detailedReward` | `list` of [`BucketItem`](#bucketitem) |  |
| `division` | `division` | `int` |  |
| `league` | `league` | `int` |  |
| `primary_reward` | `primaryReward` | `list` of [`BucketItem`](#bucketitem) |  |

### `TerritoryTournamentDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `complete_rank_reward_preview` | `completeRankRewardPreview` | `list` of [`RankRewardPreview`](#rankrewardpreview) |  |
| `conflict_zone_definition` | `conflictZoneDefinition` | `list` of [`TerritoryTournamentConflictZoneDefinition`](#territorytournamentconflictzonedefinition) |  |
| `defensive_character_deploy_warning_threshold` | `defensiveCharacterDeployWarningThreshold` | `float` |  |
| `defensive_ship_deploy_warning_threshold` | `defensiveShipDeployWarningThreshold` | `float` |  |
| `description_key` | `descriptionKey` | `str` |  |
| `detail_image` | `detailImage` | `str` |  |
| `duel_zone_definition` | `duelZoneDefinition` | `list` of [`TerritoryTournamentDuelZoneDefinition`](#territorytournamentduelzonedefinition) |  |
| `dynamic_description` | `dynamicDescription` | `list` of [`DynamicDescription`](#dynamicdescription) |  |
| `granted_abilities` | `grantedAbilities` | `list` of [`MissionGrantedAbility`](#missiongrantedability) |  |
| `icon_prefab` | `iconPrefab` | `str` |  |
| `id` | `id` | `str` |  |
| `local_notifications` | `localNotifications` | `list` of [`TerritoryLocalNote`](#territorylocalnote) |  |
| `match_count` | `matchCount` | `int` |  |
| `matchmaking_duration` | `matchmakingDuration` | `int` |  |
| `minimap_prefab` | `minimapPrefab` | `str` |  |
| `minimum_banner_event_reward_threshold` | `minimumBannerEventRewardThreshold` | `int` |  |
| `minimum_banner_round_reward_threshold` | `minimumBannerRoundRewardThreshold` | `int` |  |
| `name_key` | `nameKey` | `str` |  |
| `no_join_duration` | `noJoinDuration` | `int` |  |
| `prefab_name` | `prefabName` | `str` |  |
| `restrict_setup_during_attack_phase` | `restrictSetupDuringAttackPhase` | `bool` |  |
| `round_count` | `roundCount` | `int` |  |
| `round_reward_preview` | `roundRewardPreview` | `list` of [`RankRewardPreview`](#rankrewardpreview) |  |
| `round_season_reward_table_id` | `roundSeasonRewardTableId` | `str` |  |
| `round_tally_duration` | `roundTallyDuration` | `int` |  |
| `saved_squad_config_id` | `savedSquadConfigId` | `str` |  |
| `season_points_per_banner_percent` | `seasonPointsPerBannerPercent` | `int` |  |
| `territory_category` | `territoryCategory` | `str` |  |

### `TerritoryTournamentDivisionDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `icon` | `icon` | `str` |  |
| `id` | `id` | `int` |  |
| `name_key` | `nameKey` | `str` |  |

### `TerritoryTournamentDuelZoneDefinition`

Held by [`TerritoryTournamentDefinition`](#territorytournamentdefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `battle_environments` | `battleEnvironments` | `list` of [`Environment`](#environment) |  |
| `defense_entry_category_allowed` | `defenseEntryCategoryAllowed` | [`EntryCategoryAllowed`](#entrycategoryallowed) or `None` |  |
| `duel_detail` | `duelDetail` | `str` |  |
| `duel_image` | `duelImage` | `str` |  |
| `duel_requirement` | `duelRequirement` | `str` |  |
| `entry_category_allowed` | `entryCategoryAllowed` | [`EntryCategoryAllowed`](#entrycategoryallowed) or `None` |  |
| `point_structure` | `pointStructure` | [`TerritoryWarPointStructure`](#territorywarpointstructure) or `None` |  |
| `save_squad_zone_number` | `saveSquadZoneNumber` | `int` |  |
| `zone_definition` | `zoneDefinition` | [`TerritoryZoneDefinition`](#territoryzonedefinition) or `None` |  |

### `TerritoryTournamentLeagueDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `blank_icon` | `blankIcon` | `str` |  |
| `icon` | `icon` | `str` |  |
| `id` | `id` | `str` |  |
| `name_key` | `nameKey` | `str` |  |
| `portrait_frame` | `portraitFrame` | `str` |  |
| `rank` | `rank` | `int` |  |
| `sprite` | `sprite` | `str` |  |

### `TerritoryWarConflictZoneDefinition`

Held by [`TerritoryWarDefinition`](#territorywardefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `battle_environments` | `battleEnvironments` | `list` of [`Environment`](#environment) |  |
| `combat_type` | `combatType` | `int` | enum `CombatType` |
| `complete_zone_reward` | `completeZoneReward` | [`TerritoryReward`](#territoryreward) or `None` |  |
| `complete_zone_reward_per_defensive_squad` | `completeZoneRewardPerDefensiveSquad` | [`TerritoryReward`](#territoryreward) or `None` |  |
| `conflict_detail` | `conflictDetail` | `str` |  |
| `conflict_image` | `conflictImage` | `str` |  |
| `conflict_requirement` | `conflictRequirement` | `str` |  |
| `defense_entry_category_allowed` | `defenseEntryCategoryAllowed` | [`EntryCategoryAllowed`](#entrycategoryallowed) or `None` |  |
| `deploy_defensive_squad_reward` | `deployDefensiveSquadReward` | [`TerritoryReward`](#territoryreward) or `None` |  |
| `entry_category_allowed` | `entryCategoryAllowed` | [`EntryCategoryAllowed`](#entrycategoryallowed) or `None` |  |
| `offensive_win_reward` | `offensiveWinReward` | [`TerritoryReward`](#territoryreward) or `None` |  |
| `point_structure` | `pointStructure` | [`TerritoryWarPointStructure`](#territorywarpointstructure) or `None` |  |
| `zone_definition` | `zoneDefinition` | [`TerritoryZoneDefinition`](#territoryzonedefinition) or `None` |  |

### `TerritoryWarConflictZoneStatus`

Held by [`TerritoryWarGuildStatus`](#territorywarguildstatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `defeated_squad_count` | `defeatedSquadCount` | `int` |  |
| `squad_capacity` | `squadCapacity` | `int` |  |
| `squad_count` | `squadCount` | `int` |  |
| `war_squad` | `warSquad` | `list` of [`TerritoryWarSquad`](#territorywarsquad) |  |
| `zone_status` | `zoneStatus` | [`TerritoryZoneStatus`](#territoryzonestatus) or `None` |  |

### `TerritoryWarDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `command_notification_cooldown_duration` | `commandNotificationCooldownDuration` | `int` |  |
| `default_character_battle_environments` | `defaultCharacterBattleEnvironments` | `list` of [`Environment`](#environment) |  |
| `default_ship_battle_environments` | `defaultShipBattleEnvironments` | `list` of [`Environment`](#environment) |  |
| `defensive_character_deploy_warning_threshold` | `defensiveCharacterDeployWarningThreshold` | `float` |  |
| `defensive_ship_deploy_warning_threshold` | `defensiveShipDeployWarningThreshold` | `float` |  |
| `description_key` | `descriptionKey` | `str` |  |
| `detail_image` | `detailImage` | `str` |  |
| `dynamic_description` | `dynamicDescription` | `list` of [`DynamicDescription`](#dynamicdescription) |  |
| `first_reward_preview` | `firstRewardPreview` | `list` of [`RankRewardPreview`](#rankrewardpreview) |  |
| `granted_abilities` | `grantedAbilities` | `list` of [`MissionGrantedAbility`](#missiongrantedability) |  |
| `hide_leaderboard` | `hideLeaderboard` | `bool` |  |
| `icon_prefab` | `iconPrefab` | `str` |  |
| `id` | `id` | `str` |  |
| `join_event_action_cap_key` | `joinEventActionCapKey` | `str` |  |
| `leaderboard_key` | `leaderboardKey` | `str` |  |
| `local_notifications` | `localNotifications` | `list` of [`TerritoryLocalNote`](#territorylocalnote) |  |
| `map_type_name_key` | `mapTypeNameKey` | `str` |  |
| `matchmaking_duration` | `matchmakingDuration` | `int` |  |
| `max_participants` | `maxParticipants` | `int` |  |
| `min_member_level_for_commanding_guild` | `minMemberLevelForCommandingGuild` | `int` | enum `GuildMemberLevel` |
| `min_member_level_for_reporting_opponent` | `minMemberLevelForReportingOpponent` | `int` | enum `GuildMemberLevel` |
| `min_participants` | `minParticipants` | `int` |  |
| `min_player_score_requirement` | `minPlayerScoreRequirement` | `int` |  |
| `min_score_requirement` | `minScoreRequirement` | `str` | int64 |
| `minimap_prefab` | `minimapPrefab` | `str` |  |
| `name_key` | `nameKey` | `str` |  |
| `prefab_name` | `prefabName` | `str` |  |
| `recon_zone_definition` | `reconZoneDefinition` | `list` of [`TerritoryReconZoneDefinition`](#territoryreconzonedefinition) |  |
| `restrict_setup_during_attack_phase` | `restrictSetupDuringAttackPhase` | `bool` |  |
| `reward_structure` | `rewardStructure` | `int` | enum `TerritoryRewardStructure` |
| `round_count` | `roundCount` | `int` |  |
| `round_tally_duration` | `roundTallyDuration` | `int` |  |
| `second_reward_preview` | `secondRewardPreview` | `list` of [`RankRewardPreview`](#rankrewardpreview) |  |
| `setup_duration` | `setupDuration` | `int` |  |
| `show_timer_on_event` | `showTimerOnEvent` | `bool` |  |
| `stat_category` | `statCategory` | `list` of [`TerritoryMapStatCategory`](#territorymapstatcategory) |  |
| `terrain_prefab_name` | `terrainPrefabName` | `str` |  |
| `unique_join_id` | `uniqueJoinId` | `str` |  |
| `war_conflict_zone_definition` | `warConflictZoneDefinition` | `list` of [`TerritoryWarConflictZoneDefinition`](#territorywarconflictzonedefinition) |  |

### `TerritoryWarGuildStatus`

Held by [`TerritoryWarStatus`](#territorywarstatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `conflict_status` | `conflictStatus` | `list` of [`TerritoryWarConflictZoneStatus`](#territorywarconflictzonestatus) |  |
| `profile` | `profile` | [`TerritoryGuildProfile`](#territoryguildprofile) or `None` |  |
| `recon_status` | `reconStatus` | `list` of [`TerritoryReconZoneStatus`](#territoryreconzonestatus) |  |

### `TerritoryWarParticipant`

Held by [`TerritoryWarStatus`](#territorywarstatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `eligible` | `eligible` | `bool` |  |
| `join_time` | `joinTime` | `str` | int64 |
| `member_id` | `memberId` | `str` |  |
| `power` | `power` | `int` |  |

### `TerritoryWarPlayerStatus`

Held by [`TerritoryWarStatus`](#territorywarstatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `datacron_roster` | `datacronRoster` | `list` of [`DatacronBattleStat`](#datacronbattlestat) |  |
| `datacron_status` | `datacronStatus` | `list` of [`TerritoryPlayerDatacronStatus`](#territoryplayerdatacronstatus) |  |
| `unit_status` | `unitStatus` | `list` of [`TerritoryPlayerUnitStatus`](#territoryplayerunitstatus) |  |
| `war_roster` | `warRoster` | `list` of [`UnitBattleStat`](#unitbattlestat) |  |

### `TerritoryWarPointStructure`

Held by [`TerritoryTournamentDuelZoneDefinition`](#territorytournamentduelzonedefinition), [`TerritoryWarConflictZoneDefinition`](#territorywarconflictzonedefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `complete_zone_reward` | `completeZoneReward` | [`TerritoryReward`](#territoryreward) or `None` |  |
| `complete_zone_reward_per_defensive_squad` | `completeZoneRewardPerDefensiveSquad` | [`TerritoryReward`](#territoryreward) or `None` |  |
| `defend_defeat_bonus` | `defendDefeatBonus` | `list` of [`GraduatingTerritoryReward`](#graduatingterritoryreward) |  |
| `deploy_defensive_squad_reward` | `deployDefensiveSquadReward` | [`TerritoryReward`](#territoryreward) or `None` |  |
| `empty_squad_slot_bonus` | `emptySquadSlotBonus` | [`TerritoryReward`](#territoryreward) or `None` |  |
| `enemy_defeated_bonus` | `enemyDefeatedBonus` | [`TerritoryReward`](#territoryreward) or `None` |  |
| `first_attack_bonus` | `firstAttackBonus` | [`TerritoryReward`](#territoryreward) or `None` |  |
| `full_health_unit_bonus` | `fullHealthUnitBonus` | [`TerritoryReward`](#territoryreward) or `None` |  |
| `full_protection_unit_bonus` | `fullProtectionUnitBonus` | [`TerritoryReward`](#territoryreward) or `None` |  |
| `offensive_win_reward` | `offensiveWinReward` | [`TerritoryReward`](#territoryreward) or `None` |  |
| `surviving_squad_unit_bonus` | `survivingSquadUnitBonus` | [`TerritoryReward`](#territoryreward) or `None` |  |

### `TerritoryWarResult`

Held by [`Guild`](#guild).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `end_time_seconds` | `endTimeSeconds` | `str` | int64 |
| `opponent_guild_profile` | `opponentGuildProfile` | [`TerritoryGuildProfile`](#territoryguildprofile) or `None` |  |
| `opponent_score` | `opponentScore` | `str` | int64 |
| `power` | `power` | `int` |  |
| `score` | `score` | `str` | int64 |
| `start_time` | `startTime` | `str` | int64 |
| `territory_war_id` | `territoryWarId` | `str` |  |

### `TerritoryWarSquad`

Held by [`TerritoryWarConflictZoneStatus`](#territorywarconflictzonestatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `crew_info` | `crewInfo` | `list` of [`UnitTierSummary`](#unittiersummary) |  |
| `lock_name` | `lockName` | `str` |  |
| `player_id` | `playerId` | `str` |  |
| `player_name` | `playerName` | `str` |  |
| `power` | `power` | `int` |  |
| `squad` | `squad` | [`Squad`](#squad) or `None` |  |
| `squad_id` | `squadId` | `str` |  |
| `squad_status` | `squadStatus` | `int` | enum `TerritoryWarSquadStatus` |
| `successful_defends` | `successfulDefends` | `int` |  |

### `TerritoryWarStatus`

Held by [`Guild`](#guild).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `away_guild` | `awayGuild` | [`TerritoryWarGuildStatus`](#territorywarguildstatus) or `None` |  |
| `channel_id` | `channelId` | `str` |  |
| `current_round` | `currentRound` | `int` |  |
| `current_round_end_time` | `currentRoundEndTime` | `str` | int64 |
| `current_stat` | `currentStat` | `list` of [`TerritoryMapStat`](#territorymapstat) |  |
| `definition_id` | `definitionId` | `str` |  |
| `excluded_from_war` | `excludedFromWar` | `bool` |  |
| `has_reported_enemy_guild` | `hasReportedEnemyGuild` | `bool` |  |
| `home_guild` | `homeGuild` | [`TerritoryWarGuildStatus`](#territorywarguildstatus) or `None` |  |
| `instance_id` | `instanceId` | `str` |  |
| `last_command_notification_time` | `lastCommandNotificationTime` | `str` | int64 |
| `map_completed_early` | `mapCompletedEarly` | `bool` |  |
| `opted_in_member` | `optedInMember` | `list` of [`TerritoryWarParticipant`](#territorywarparticipant) |  |
| `opted_in_member_id` | `optedInMemberId` | `list` of `str` |  |
| `player_status` | `playerStatus` | [`TerritoryWarPlayerStatus`](#territorywarplayerstatus) or `None` |  |

### `TerritoryZoneDefinition`

Held by [`TerritoryBattleConflictZoneDefinition`](#territorybattleconflictzonedefinition), [`TerritoryBonusZoneDefinition`](#territorybonuszonedefinition), [`TerritoryCovertZoneDefinition`](#territorycovertzonedefinition), [`TerritoryReconZoneDefinition`](#territoryreconzonedefinition), [`TerritoryStrikeZoneDefinition`](#territorystrikezonedefinition), [`TerritoryTournamentConflictZoneDefinition`](#territorytournamentconflictzonedefinition), [`TerritoryTournamentDuelZoneDefinition`](#territorytournamentduelzonedefinition), [`TerritoryWarConflictZoneDefinition`](#territorywarconflictzonedefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `description_key` | `descriptionKey` | `str` |  |
| `detail_view_icon_override_name` | `detailViewIconOverrideName` | `str` |  |
| `granted_abilities` | `grantedAbilities` | `list` of [`MissionGrantedAbility`](#missiongrantedability) |  |
| `linked_conflict_id` | `linkedConflictId` | `str` |  |
| `map_icon_override_name` | `mapIconOverrideName` | `str` |  |
| `max_attempts_allowed` | `maxAttemptsAllowed` | `int` |  |
| `max_unit_count_per_player` | `maxUnitCountPerPlayer` | `int` |  |
| `name_key` | `nameKey` | `str` |  |
| `prefab_name` | `prefabName` | `str` |  |
| `unlock_requirement` | `unlockRequirement` | [`Requirement`](#requirement) or `None` |  |
| `zone_id` | `zoneId` | `str` |  |

### `TerritoryZoneStatus`

Held by [`TerritoryConflictZoneStatus`](#territoryconflictzonestatus), [`TerritoryCovertZoneStatus`](#territorycovertzonestatus), [`TerritoryReconZoneStatus`](#territoryreconzonestatus), [`TerritoryStrikeZoneStatus`](#territorystrikezonestatus), [`TerritoryWarConflictZoneStatus`](#territorywarconflictzonestatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `channel_id` | `channelId` | `str` |  |
| `command_message` | `commandMessage` | `str` |  |
| `command_state` | `commandState` | `int` | enum `TerritoryZoneCommandState` |
| `score` | `score` | `str` | int64 |
| `zone_id` | `zoneId` | `str` |  |
| `zone_state` | `zoneState` | `int` | enum `TerritoryZoneState` |

### `TimeZoneChangeConfig`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `allowed_changes_loc_key` | `allowedChangesLocKey` | `str` |  |
| `allowed_changes_per_period` | `allowedChangesPerPeriod` | `int` |  |
| `allowed_changes_reset_loc_key` | `allowedChangesResetLocKey` | `str` |  |
| `max_time_zone_change_hours_exclusive` | `maxTimeZoneChangeHoursExclusive` | `int` |  |
| `time_zone_change_cooldown_id` | `timeZoneChangeCooldownId` | `str` |  |
| `time_zone_definition` | `timeZoneDefinition` | `list` of [`TimeZoneDefinition`](#timezonedefinition) |  |

### `TimeZoneDefinition`

Held by [`TimeZoneChangeConfig`](#timezonechangeconfig).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `primary` | `primary` | `bool` |  |
| `time_zone_offset_minutes` | `timeZoneOffsetMinutes` | `int` |  |

### `Unit`

Held by [`ForcedPlayerSquad`](#forcedplayersquad), [`GuildInviteStatus`](#guildinvitestatus), [`LeaderboardPlayer`](#leaderboardplayer), [`PlayerProfile`](#playerprofile).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `current_level` | `currentLevel` | `int` |  |
| `current_rarity` | `currentRarity` | `int` | enum `Rarity` |
| `current_tier` | `currentTier` | `int` | enum `UnitTier` |
| `current_xp` | `currentXp` | `int` |  |
| `definition_id` | `definitionId` | `str` |  |
| `equipment` | `equipment` | `list` of [`EquipmentSlot`](#equipmentslot) |  |
| `equipped_stat_mod` | `equippedStatMod` | `list` of [`StatMod`](#statmod) |  |
| `equipped_stat_mod_old` | `equippedStatModOld` | `list` of `str` |  |
| `id` | `id` | `str` |  |
| `promotion_recipe_reference` | `promotionRecipeReference` | `str` |  |
| `purchased_ability_id` | `purchasedAbilityId` | `list` of `str` |  |
| `relic` | `relic` | [`Relic`](#relic) or `None` |  |
| `skill` | `skill` | `list` of [`Skill`](#skill) |  |
| `unit_stat` | `unitStat` | [`StatDef`](#statdef) or `None` |  |

### `UnitBattleStat`

Held by [`SquadCell`](#squadcell), [`TerritoryWarPlayerStatus`](#territorywarplayerstatus).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `action_count_max` | `actionCountMax` | `int` |  |
| `action_count_min` | `actionCountMin` | `int` |  |
| `battle_stat` | `battleStat` | [`StatDef`](#statdef) or `None` |  |
| `enable_leader_ability` | `enableLeaderAbility` | `bool` |  |
| `equipment` | `equipment` | `list` of [`EquipmentSlot`](#equipmentslot) |  |
| `era_level` | `eraLevel` | `int` |  |
| `level` | `level` | `int` |  |
| `override_all_stats_multiplier` | `overrideAllStatsMultiplier` | `float` |  |
| `override_all_stats_table` | `overrideAllStatsTable` | `str` |  |
| `override_stat_multiplier` | `overrideStatMultiplier` | `list` of [`Stat`](#stat) |  |
| `purchased_ability_id` | `purchasedAbilityId` | `list` of `str` |  |
| `skill` | `skill` | `list` of [`Skill`](#skill) |  |
| `skip_stats_overwrite` | `skipStatsOverwrite` | `bool` |  |
| `stat_group_status` | `statGroupStatus` | `list` of [`EraUnitStatGroupStatus`](#eraunitstatgroupstatus) |  |
| `stat_mod` | `statMod` | `list` of [`StatMod`](#statmod) |  |
| `threat_level_override` | `threatLevelOverride` | `int` | enum `ThreatLevel` |
| `tier` | `tier` | `int` | enum `UnitTier` |
| `unit_def_id` | `unitDefId` | `str` |  |
| `unit_id` | `unitId` | `str` |  |
| `unit_relic_tier` | `unitRelicTier` | `int` | enum `RelicTier` |

### `UnitDef`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `action_count_max` | `actionCountMax` | `int` |  |
| `action_count_min` | `actionCountMin` | `int` |  |
| `associated_event_id` | `associatedEventId` | `str` |  |
| `base_id` | `baseId` | `str` |  |
| `base_power` | `basePower` | `int` |  |
| `base_stat` | `baseStat` | [`StatDef`](#statdef) or `None` |  |
| `basic_attack` | `basicAttack` | [`Ability`](#ability) or `None` |  |
| `basic_attack_ref` | `basicAttackRef` | [`AbilityReference`](#abilityreference) or `None` |  |
| `battle_portrait_name_key` | `battlePortraitNameKey` | `str` |  |
| `battle_portrait_prefab` | `battlePortraitPrefab` | `str` |  |
| `battle_portrait_texture` | `battlePortraitTexture` | `str` |  |
| `big` | `big` | `bool` |  |
| `capital_unlock_key` | `capitalUnlockKey` | `str` |  |
| `category_id` | `categoryId` | `list` of `str` |  |
| `combat_type` | `combatType` | `int` | enum `CombatType` |
| `command_cost` | `commandCost` | `int` |  |
| `creation_recipe_reference` | `creationRecipeReference` | `str` |  |
| `crew` | `crew` | `list` of [`CrewMember`](#crewmember) |  |
| `crew_contribution_table_id` | `crewContributionTableId` | `str` |  |
| `desc_key` | `descKey` | `str` |  |
| `effect_icon_priority_override` | `effectIconPriorityOverride` | `list` of `str` |  |
| `era_thumbnail_name` | `eraThumbnailName` | `str` |  |
| `example_squad` | `exampleSquad` | `list` of [`RecommendedSquad`](#recommendedsquad) |  |
| `featured_end_time` | `featuredEndTime` | `str` | int64 |
| `force_alignment` | `forceAlignment` | `int` | enum `ForceAlignment` |
| `grant_start_time` | `grantStartTime` | `str` | int64 |
| `hide_in_turn_order` | `hideInTurnOrder` | `bool` |  |
| `id` | `id` | `str` |  |
| `leader_ability` | `leaderAbility` | [`Ability`](#ability) or `None` |  |
| `leader_ability_ref` | `leaderAbilityRef` | [`AbilityReference`](#abilityreference) or `None` |  |
| `legend` | `legend` | `bool` |  |
| `limit_break` | `limitBreak` | `list` of [`Ability`](#ability) |  |
| `limit_break_ref` | `limitBreakRef` | `list` of [`AbilityReference`](#abilityreference) |  |
| `loaned_unit` | `loanedUnit` | `bool` |  |
| `max_level_override` | `maxLevelOverride` | `int` |  |
| `max_rarity` | `maxRarity` | `int` | enum `Rarity` |
| `mod_recommendation` | `modRecommendation` | `list` of [`UnitModRecommendation`](#unitmodrecommendation) |  |
| `name_key` | `nameKey` | `str` |  |
| `obtainable` | `obtainable` | `bool` |  |
| `obtainable_time` | `obtainableTime` | `str` | int64 |
| `primary_stat` | `primaryStat` | `str` |  |
| `primary_unit_stat` | `primaryUnitStat` | `int` | enum `UnitStat` |
| `promotion_recipe_reference` | `promotionRecipeReference` | `str` |  |
| `rarity` | `rarity` | `int` | enum `Rarity` |
| `relic_definition` | `relicDefinition` | [`RelicDefinition`](#relicdefinition) or `None` |  |
| `require_ultimate_unlock` | `requireUltimateUnlock` | `bool` |  |
| `skill_reference` | `skillReference` | `list` of [`SkillDefinitionReference`](#skilldefinitionreference) |  |
| `squad_position_priority` | `squadPositionPriority` | `int` |  |
| `stat_progression_id` | `statProgressionId` | `str` |  |
| `summon_stat_table` | `summonStatTable` | `list` of [`SummonStatTable`](#summonstattable) |  |
| `threat_level` | `threatLevel` | `int` | enum `ThreatLevel` |
| `thumb_image_turn_order` | `thumbImageTurnOrder` | `str` |  |
| `thumbnail_name` | `thumbnailName` | `str` |  |
| `training_cost_multiplier_override` | `trainingCostMultiplierOverride` | `int` |  |
| `training_xp_worth_base_value_override` | `trainingXpWorthBaseValueOverride` | `int` |  |
| `unique_ability` | `uniqueAbility` | `list` of [`Ability`](#ability) |  |
| `unique_ability_ref` | `uniqueAbilityRef` | `list` of [`AbilityReference`](#abilityreference) |  |
| `unit_class` | `unitClass` | `int` | enum `UnitClass` |
| `unit_prefab` | `unitPrefab` | `str` |  |
| `unit_tier` | `unitTier` | `list` of [`UnitTierDef`](#unittierdef) |  |
| `xp_table_id` | `xpTableId` | `str` |  |

### `UnitDefPreview`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `basic_attack_ref` | `basicAttackRef` | [`AbilityReference`](#abilityreference) or `None` |  |
| `id` | `id` | `str` |  |
| `limit_break_ref` | `limitBreakRef` | `list` of [`AbilityReference`](#abilityreference) |  |
| `name_key` | `nameKey` | `str` |  |
| `thumbnail_name` | `thumbnailName` | `str` |  |
| `unique_ability_ref` | `uniqueAbilityRef` | `list` of [`AbilityReference`](#abilityreference) |  |

### `UnitGuideDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `action_link` | `actionLink` | `str` |  |
| `action_link_image` | `actionLinkImage` | `str` |  |
| `activity_id` | `activityId` | `str` |  |
| `additional_activation_requirement_id` | `additionalActivationRequirementId` | `str` |  |
| `banner_image` | `bannerImage` | `str` |  |
| `banner_image_subtext_key` | `bannerImageSubtextKey` | `str` |  |
| `campaign_element_identifier` | `campaignElementIdentifier` | [`CampaignElementIdentifier`](#campaignelementidentifier) or `None` |  |
| `character_recommended_entry_category` | `characterRecommendedEntryCategory` | [`EntryCategoryAllowed`](#entrycategoryallowed) or `None` |  |
| `description_key` | `descriptionKey` | `str` |  |
| `display_enabled` | `displayEnabled` | `bool` |  |
| `featured` | `featured` | `bool` |  |
| `galactic_legend` | `galacticLegend` | `bool` |  |
| `hidden_unit_count` | `hiddenUnitCount` | `int` |  |
| `in_preview` | `inPreview` | `bool` |  |
| `override_texture` | `overrideTexture` | `str` |  |
| `preview_art_image` | `previewArtImage` | `str` |  |
| `recommendation_requirement_id` | `recommendationRequirementId` | `str` |  |
| `ship_recommended_entry_category` | `shipRecommendedEntryCategory` | [`EntryCategoryAllowed`](#entrycategoryallowed) or `None` |  |
| `subtitle_key` | `subtitleKey` | `str` |  |
| `title_key` | `titleKey` | `str` |  |
| `type` | `type` | `int` | enum `UnitGuideActivityType` |
| `unit_base_id` | `unitBaseId` | `str` |  |
| `unit_stage_prefab` | `unitStagePrefab` | `str` |  |
| `upcoming_event_key` | `upcomingEventKey` | `str` |  |

### `UnitGuideLayout`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `layout_tier` | `layoutTier` | `list` of [`UnitGuideLayoutTier`](#unitguidelayouttier) |  |
| `tab_title_key` | `tabTitleKey` | `str` |  |

### `UnitGuideLayoutLine`

Held by [`UnitGuideLayoutTier`](#unitguidelayouttier).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `unit_guide_id` | `unitGuideId` | `list` of `str` |  |

### `UnitGuideLayoutTier`

Held by [`UnitGuideLayout`](#unitguidelayout).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `layout_line` | `layoutLine` | `list` of [`UnitGuideLayoutLine`](#unitguidelayoutline) |  |
| `subtitle_key` | `subtitleKey` | `str` |  |
| `title_key` | `titleKey` | `str` |  |

### `UnitModRecommendation`

Held by [`UnitDef`](#unitdef).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `recommendation_set_id` | `recommendationSetId` | `str` |  |
| `unit_tier` | `unitTier` | `int` | enum `UnitTier` |

### `UnitReplacement`

Held by [`CampaignNodeMission`](#campaignnodemission).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `replacement_unit_id` | `replacementUnitId` | `str` |  |
| `source_unit_id` | `sourceUnitId` | `str` |  |

### `UnitTierDef`

Held by [`UnitDef`](#unitdef).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `base_stat` | `baseStat` | [`StatDef`](#statdef) or `None` |  |
| `equipment_set` | `equipmentSet` | `list` of `str` |  |
| `tier` | `tier` | `int` | enum `UnitTier` |

### `UnitTierSummary`

Held by [`TerritoryWarSquad`](#territorywarsquad).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `base_id` | `baseId` | `str` |  |
| `tier` | `tier` | `int` | enum `UnitTier` |
| `unit_relic_tier` | `unitRelicTier` | `int` | enum `RelicTier` |

### `UnitUpgrade`

Held by [`GalacticBundle`](#galacticbundle), [`LightspeedTokenDefinition`](#lightspeedtokendefinition).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `ability_descriptive_tag_skill_tier` | `abilityDescriptiveTagSkillTier` | `list` of [`TagTier`](#tagtier) |  |
| `basic_skill_tier` | `basicSkillTier` | `int` |  |
| `exclude_omicron_skills` | `excludeOmicronSkills` | `bool` |  |
| `exclude_zeta_skills` | `excludeZetaSkills` | `bool` |  |
| `id` | `id` | `str` |  |
| `leader_skill_tier` | `leaderSkillTier` | `int` |  |
| `level` | `level` | `int` |  |
| `rarity` | `rarity` | `int` | enum `Rarity` |
| `relic_tier` | `relicTier` | `int` | enum `RelicTier` |
| `skill_override` | `skillOverride` | `list` of [`SkillUpgrade`](#skillupgrade) |  |
| `skill_tier` | `skillTier` | `int` |  |
| `special_skill_tier` | `specialSkillTier` | `int` |  |
| `tier` | `tier` | `int` | enum `UnitTier` |
| `unique_skill_tier` | `uniqueSkillTier` | `int` |  |

### `UnlockAnnouncementDefinition`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `feature` | `feature` | `str` |  |
| `interval` | `interval` | `int` |  |
| `message_key` | `messageKey` | `str` |  |
| `start_offset` | `startOffset` | `int` |  |

### `WarBracketDef`

Held by [`WarDef`](#wardef).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `max` | `max` | `int` |  |
| `min` | `min` | `int` |  |
| `node` | `node` | `list` of [`WarNodeDef`](#warnodedef) |  |

### `WarDef`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `bracket` | `bracket` | `list` of [`WarBracketDef`](#warbracketdef) |  |
| `daily_reset_cap_key` | `dailyResetCapKey` | `str` |  |
| `difficulty` | `difficulty` | `int` | enum `CampaignNodeDifficulty` |
| `id` | `id` | `str` |  |
| `node` | `node` | `list` of [`WarNodeDef`](#warnodedef) |  |
| `type` | `type` | `int` | enum `CombatType` |

### `WarNodeDef`

Held by [`WarBracketDef`](#warbracketdef), [`WarDef`](#wardef).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `combat_type` | `combatType` | `int` | enum `CombatType` |
| `id` | `id` | `str` |  |
| `position` | `position` | [`Position`](#position) or `None` |  |
| `type` | `type` | `int` | enum `WarNodeType` |

### `XpTable`

Held by [`GameData`](#gamedata).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `id` | `id` | `str` |  |
| `row` | `row` | `list` of [`XpTableRow`](#xptablerow) |  |

### `XpTableRow`

Held by [`XpTable`](#xptable).

| Attribute | Response key | Type | Notes |
|-----------|--------------|------|-------|
| `index` | `index` | `int` |  |
| `xp` | `xp` | `int` |  |
