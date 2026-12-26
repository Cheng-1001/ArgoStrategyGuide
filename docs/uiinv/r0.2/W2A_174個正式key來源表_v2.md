# W2-A 174 個正式 key 的來源表（v2）

- 基準：main `bfc95b4f…`，`tests/ui_keys.json`（SHA-256 `07a1faa0fe22693b3406717d6002346d1e40c942bf258502b744162470582d90`）。
- 「#」是清冊收尾版 v5 的列號。「實測」＝用瀏覽器找到該選擇器，而且元素上的 `data-ui` 就是這個 key。

| 來源關係 | 數量 |
|---|---|
| 和清冊同名 | 109 |
| 改名 | 14 |
| 清冊一列拆成多個元素 | 49 |
| 新增：第二批附錄 A #1，R0.1 沒有這個元素 | 1 |
| 更正後改名 | 1 |
| **合計** | **174** |

| # | 正式 key | 批次 | 選擇器 | 清冊來源 | 關係 | 實測 |
|---|---|---|---|---|---|---|
| 1 | `global.header` | 1 | `header#top` | #1 `global.header` | 和清冊同名 | 符合 |
| 2 | `global.floor.trigger` | 1 | `#flTrig` | #3 `global.floor.trigger` | 和清冊同名 | 符合 |
| 3 | `global.floor.popup` | 1 | `#flPop` | #4 `global.floor.popup` | 和清冊同名 | 符合 |
| 4 | `global.nav.tabs` | 1 | `nav.tabs` | #8 `global.nav.tabs` | 和清冊同名 | 符合 |
| 5 | `global.jmfix-btn` | 1 | `#jmfixBtn` | #309 `global.jmfix-btn` | 和清冊同名 | 符合 |
| 6 | `global.collab-btn` | 1 | `#collabBtn` | #14 `global.collab-btn` | 和清冊同名 | 符合 |
| 7 | `global.about.button` | 1 | `#aboutBtn` | #15 `global.about.button` | 和清冊同名 | 符合 |
| 8 | `global.about.menu` | 1 | `#aboutMenu` | #16 `global.about.menu` | 和清冊同名 | 符合 |
| 9 | `global.search` | 1 | `#q` | #13 `global.search` | 和清冊同名 | 符合 |
| 10 | `global.floorinfo` | 1 | `#floorInfo` | #20 `global.floorinfo` | 和清冊同名 | 符合 |
| 11 | `global.codextabs` | 1 | `#codexTabs` | #10 `global.codextabs` | 和清冊同名 | 符合 |
| 12 | `global.update-bar` | 1 | `#updBar` | #18 `global.update-bar` | 和清冊同名 | 符合 |
| 13 | `map.view` | 1 | `section#view-map` | #175 `map.view.section` | 改名 | 符合 |
| 14 | `monsters.view` | 1 | `section#view-monsters` | #77 `monsters.view.container` | 改名 | 符合 |
| 15 | `items.view` | 1 | `section#view-items` | #140 `items.view.container` | 改名 | 符合 |
| 16 | `npcs.view` | 1 | `section#view-npcs` | #160 `npcs.view.container` | 改名 | 符合 |
| 17 | `props.view` | 1 | `section#view-props` | #122 `props.view.container` | 改名 | 符合 |
| 18 | `recipes.view` | 1 | `section#view-recipes` | #226 `recipes.view.section` | 改名 | 符合 |
| 19 | `dungeons.view` | 1 | `section#view-dungeons` | #241 `dungeons.view.section` | 改名 | 符合 |
| 20 | `quests.view` | 1 | `section#view-quests` | #210 `quests.view.section` | 改名 | 符合 |
| 21 | `equip.view` | 1 | `section#view-equip` | #97 `equip.view.container` | 改名 | 符合 |
| 22 | `classes.view` | 1 | `section#view-classes` | #252 `classes.view.section` | 改名 | 符合 |
| 23 | `bosses.view` | 1 | `section#view-bosses` | #259 `bosses.view.section` | 清冊一列拆成多個元素 | 符合 |
| 24 | `report.view` | 1 | `section#view-report` | #264 `report.view` | 和清冊同名 | 符合 |
| 25 | `jmfix.view` | 1 | `section#view-jmfix` | #310 `jmfix.view` | 和清冊同名 | 符合 |
| 26 | `about.view` | 1 | `section#view-about` | #301 `about.view` | 和清冊同名 | 符合 |
| 27 | `changelog.view` | 1 | `section#view-changelog` | #306 `changelog.view` | 和清冊同名 | 符合 |
| 28 | `map.view.stage` | 1 | `#stage` | #176 `map.view.stage` | 和清冊同名 | 符合 |
| 29 | `map.view.world` | 1 | `#world` | #177 `map.view.world` | 和清冊同名 | 符合 |
| 30 | `map.base.image` | 1 | `#mapImg` | #178 `map.base.image` | 和清冊同名 | 符合 |
| 31 | `monsters.list.container` | 1 | `#lMon` | #83 `monsters.list.container` | 和清冊同名 | 符合 |
| 32 | `items.list.container` | 1 | `#lItem` | #150 `items.list.container` | 和清冊同名 | 符合 |
| 33 | `npcs.list.container` | 1 | `#lNpc` | #165 `npcs.list.container` | 和清冊同名 | 符合 |
| 34 | `quests.list.container` | 1 | `#lQ` | #215 `quests.list.container` | 和清冊同名 | 符合 |
| 35 | `equip.list.container` | 1 | `#lEq` | #109 `equip.list.container` | 和清冊同名 | 符合 |
| 36 | `props.list.container` | 1 | `#lPr` | #131 `props.list.container` | 和清冊同名 | 符合 |
| 37 | `recipes.list.container` | 1 | `#lRc` | #231 `recipes.list.container` | 和清冊同名 | 符合 |
| 38 | `dungeons.list.container` | 1 | `#lDg` | #242 `dungeons.list.container` | 和清冊同名 | 符合 |
| 39 | `classes.list.container` | 1 | `#lCls` | #253 `classes.list.container` | 和清冊同名 | 符合 |
| 40 | `panel.root` | 1 | `aside#panel` | #45 `panel.root` | 和清冊同名 | 符合 |
| 41 | `panel.crumb` | 1 | `#pCrumb` | #46 `panel.crumb` | 和清冊同名 | 符合 |
| 42 | `panel.close` | 1 | `#pClose` | #47 `panel.close` | 和清冊同名 | 符合 |
| 43 | `panel.body` | 1 | `#pBody` | #48 `panel.body` | 和清冊同名 | 符合 |
| 44 | `popup.layer` | 1 | `#gvLayer` | #50 `popup.layer` | 和清冊同名 | 符合 |
| 45 | `popup.window` | 1 | `#gvLayer .gvbox` | #51 `popup.window` | 和清冊同名 | 符合 |
| 46 | `floatmap.window` | 1 | `#rwin` | #53 `floatmap.window` | 和清冊同名 | 符合 |
| 47 | `cwin.window` | 1 | `#cwin` | #55 `cwin.window` | 和清冊同名 | 符合 |
| 48 | `imgzoom.viewer` | 1 | `body>.imgzoom` | #56 `imgzoom.viewer` | 和清冊同名 | 符合 |
| 49 | `report.jmpack.card` | 1 | `#jmPack` | #283 `report.jmpack.card` | 和清冊同名 | 符合 |
| 50 | `global.floor.picker` | 2 | `#floorPick` | — | 新增：第二批附錄 A #1，R0.1 沒有這個元素 | 符合 |
| 51 | `global.floor.jump-form` | 2 | `#flForm` | #5 `global.floor.jump-form` | 和清冊同名 | 符合 |
| 52 | `global.floor.jump-form.input` | 2 | `#flJump` | #5 `global.floor.jump-form` | 清冊一列拆成多個元素 | 符合 |
| 53 | `global.floor.jump-form.message` | 2 | `#flMsg` | #5 `global.floor.jump-form` | 清冊一列拆成多個元素 | 符合 |
| 54 | `global.floor.grid` | 2 | `#flGrid` | #6 `global.floor.cell` | 改名 | 符合 |
| 55 | `global.about.menu.info` | 2 | `#aboutInfo` | #16 `global.about.menu` | 清冊一列拆成多個元素 | 符合 |
| 56 | `global.about.menu.changelog` | 2 | `#logBtn` | #16 `global.about.menu` | 清冊一列拆成多個元素 | 符合 |
| 57 | `global.about.menu.tour` | 2 | `#tourBtn` | #16 `global.about.menu` | 清冊一列拆成多個元素 | 符合 |
| 58 | `map.base.preview` | 2 | `#mapLo` | #178 `map.base.image` | 清冊一列拆成多個元素 | 符合 |
| 59 | `map.base.tiles` | 2 | `#tiles` | #180 `map.base.tiles` | 和清冊同名 | 符合 |
| 60 | `map.overlay.no-map` | 2 | `#noMap` | #179 `map.overlay.no-map` | 和清冊同名 | 符合 |
| 61 | `map.overlay.note` | 2 | `#mapNote` | #189 `map.overlay.note` | 和清冊同名 | 符合 |
| 62 | `map.overlay.credit` | 2 | `#jmCredit` | #190 `map.overlay.credit` | 和清冊同名 | 符合 |
| 63 | `map.overlay.search-hint` | 2 | `#srchHint` | #191 `map.overlay.search-hint` | 和清冊同名 | 符合 |
| 64 | `map.overlay.search-hint.clear` | 2 | `#srchClr` | #191 `map.overlay.search-hint` | 清冊一列拆成多個元素 | 符合 |
| 65 | `map.legend.filter-button` | 2 | `#filterBtn` | #182 `map.legend.filter-button` | 和清冊同名 | 符合 |
| 66 | `map.legend.base-button` | 2 | `#baseBtn` | #181 `map.legend.base-button@f1-2` | 改名 | 符合 |
| 67 | `map.legend.dungeon-select@f1` | 2 | `#dgSel` | #183 `map.legend.dungeon-select@f1` | 和清冊同名 | 符合 |
| 68 | `map.legend.dungeon-back@f1` | 2 | `#dgBack` | #184 `map.legend.dungeon-back@f1` | 和清冊同名 | 符合 |
| 69 | `map.legend.layer-select@f1` | 2 | `#layerSel` | #185 `map.legend.layer-select@f1` | 和清冊同名 | 符合 |
| 70 | `map.filter.panel` | 2 | `#fpanel` | #186 `map.filter.panel` | 和清冊同名 | 符合 |
| 71 | `map.filter.panel.all` | 2 | `#fpAll` | #186 `map.filter.panel` | 清冊一列拆成多個元素 | 符合 |
| 72 | `map.filter.panel.close` | 2 | `#fpX` | #186 `map.filter.panel` | 清冊一列拆成多個元素 | 符合 |
| 73 | `map.filter.panel.categories` | 2 | `#fpCats` | #186 `map.filter.panel` | 清冊一列拆成多個元素 | 符合 |
| 74 | `map.filter.npc-groups` | 2 | `#fpNpcWrap` | #187 `map.filter.npc-groups` | 和清冊同名 | 符合 |
| 75 | `map.filter.npc-groups.body` | 2 | `#fpNpcBody` | #187 `map.filter.npc-groups` | 清冊一列拆成多個元素 | 符合 |
| 76 | `map.filter.npc-groups.all` | 2 | `#fpNpcAll` | #187 `map.filter.npc-groups` | 清冊一列拆成多個元素 | 符合 |
| 77 | `map.filter.npc-groups.none` | 2 | `#fpNpcNone` | #187 `map.filter.npc-groups` | 清冊一列拆成多個元素 | 符合 |
| 78 | `map.filter.npc-groups.list` | 2 | `#fpNpc` | #187 `map.filter.npc-groups` | 清冊一列拆成多個元素 | 符合 |
| 79 | `map.filter.npc-flyout` | 2 | `#fpFly` | #188 `map.filter.npc-flyout` | 和清冊同名 | 符合 |
| 80 | `map.overlay.route-bar` | 2 | `#routeBar` | #194 `map.overlay.route-bar` | 和清冊同名 | 符合 |
| 81 | `map.overlay.route-bar.close` | 2 | `#routeX` | #194 `map.overlay.route-bar` | 清冊一列拆成多個元素 | 符合 |
| 82 | `map.zoom.in` | 2 | `#zin` | #193 `map.zoom.buttons` | 清冊一列拆成多個元素 | 符合 |
| 83 | `map.zoom.out` | 2 | `#zout` | #193 `map.zoom.buttons` | 清冊一列拆成多個元素 | 符合 |
| 84 | `map.zoom.fit` | 2 | `#zfit` | #193 `map.zoom.buttons` | 清冊一列拆成多個元素 | 符合 |
| 85 | `map.side.list` | 2 | `#zlist` | #203 `map.side.list` | 和清冊同名 | 符合 |
| 86 | `monsters.filter.type` | 2 | `#fMonType` | #79 `monsters.filter.type` | 和清冊同名 | 符合 |
| 87 | `monsters.filter.zone` | 2 | `#fMonZone` | #80 `monsters.filter.zone` | 和清冊同名 | 符合 |
| 88 | `monsters.sort` | 2 | `#fMonSort` | #81 `monsters.sort` | 和清冊同名 | 符合 |
| 89 | `items.filter.group` | 2 | `#fItemGroup` | #142 `items.filter.group` | 和清冊同名 | 符合 |
| 90 | `items.filter.rarity` | 2 | `#fItemRar` | #143 `items.filter.rarity` | 和清冊同名 | 符合 |
| 91 | `items.filter.quest` | 2 | `#fItemQuest` | #144 `items.filter.quest` | 和清冊同名 | 符合 |
| 92 | `items.filter.drop` | 2 | `#fItemDrop` | #145 `items.filter.drop` | 和清冊同名 | 符合 |
| 93 | `items.filter.floor-only` | 2 | `#fItemAll` | #146 `items.filter.floor-only` | 和清冊同名 | 符合 |
| 94 | `items.sort` | 2 | `#fItemSort` | #147 `items.sort` | 和清冊同名 | 符合 |
| 95 | `npcs.filter.group` | 2 | `#fNpcGrp` | #162 `npcs.filter.group` | 和清冊同名 | 符合 |
| 96 | `npcs.filter.area` | 2 | `#fNpcArea` | #163 `npcs.filter.area` | 和清冊同名 | 符合 |
| 97 | `quests.filter.kind` | 2 | `#fQKind` | #211 `quests.filter.kind` | 和清冊同名 | 符合 |
| 98 | `quests.filter.town.group` | 2 | `#gQTown` | #212 `quests.filter.town` | 清冊一列拆成多個元素 | 符合 |
| 99 | `quests.filter.town` | 2 | `#fQTown` | #212 `quests.filter.town` | 和清冊同名 | 符合 |
| 100 | `quests.sort.group` | 2 | `#gQSort` | #213 `quests.filter.sort` | 清冊一列拆成多個元素 | 符合 |
| 101 | `quests.sort` | 2 | `#fQSort` | #213 `quests.filter.sort` | 清冊一列拆成多個元素 | 符合 |
| 102 | `quests.filter.notes.main` | 2 | `#qNoteMain` | #214 `quests.filter.notes` | 清冊一列拆成多個元素 | 符合 |
| 103 | `quests.filter.notes.side` | 2 | `#qNoteSide` | #214 `quests.filter.notes` | 清冊一列拆成多個元素 | 符合 |
| 104 | `equip.filter.part` | 2 | `#fEqPart` | #99 `equip.filter.part` | 和清冊同名 | 符合 |
| 105 | `equip.filter.sub.group` | 2 | `#gEqSub` | #100 `equip.filter.sub` | 清冊一列拆成多個元素 | 符合 |
| 106 | `equip.filter.sub` | 2 | `#fEqSub` | #100 `equip.filter.sub` | 和清冊同名 | 符合 |
| 107 | `equip.filter.class` | 2 | `#fEqClass` | #101 `equip.filter.class` | 和清冊同名 | 符合 |
| 108 | `equip.filter.floor` | 2 | `#fEqFl` | #102 `equip.filter.floor` | 和清冊同名 | 符合 |
| 109 | `equip.filter.rarity` | 2 | `#fEqRar` | #103 `equip.filter.rarity` | 和清冊同名 | 符合 |
| 110 | `equip.filter.level.min` | 2 | `#fEqMin` | #104 `equip.filter.level` | 清冊一列拆成多個元素 | 符合 |
| 111 | `equip.filter.level.max` | 2 | `#fEqMax` | #104 `equip.filter.level` | 清冊一列拆成多個元素 | 符合 |
| 112 | `equip.sort` | 2 | `#fEqSort` | #105 `equip.sort` | 和清冊同名 | 符合 |
| 113 | `equip.filter.effect-input` | 2 | `#fEqEff` | #106 `equip.filter.effect-input` | 和清冊同名 | 符合 |
| 114 | `equip.filter.effect-popup` | 2 | `#effPop` | #107 `equip.filter.effect-popup` | 和清冊同名 | 符合 |
| 115 | `props.filter.group` | 2 | `#fPrGroup` | #124 `props.filter.group` | 和清冊同名 | 符合 |
| 116 | `props.filter.sub.group` | 2 | `#gPrSub` | #125 `props.filter.sub` | 清冊一列拆成多個元素 | 符合 |
| 117 | `props.filter.sub` | 2 | `#fPrSub` | #125 `props.filter.sub` | 和清冊同名 | 符合 |
| 118 | `props.filter.sub2.group` | 2 | `#gPrSub2` | #126 `props.filter.sub2` | 清冊一列拆成多個元素 | 符合 |
| 119 | `props.filter.sub2` | 2 | `#fPrSub2` | #126 `props.filter.sub2` | 和清冊同名 | 符合 |
| 120 | `props.filter.floor` | 2 | `#fPrFl` | #127 `props.filter.floor` | 和清冊同名 | 符合 |
| 121 | `props.filter.rarity` | 2 | `#fPrRar` | #128 `props.filter.rarity` | 和清冊同名 | 符合 |
| 122 | `props.sort` | 2 | `#fPrSort` | #129 `props.sort` | 和清冊同名 | 符合 |
| 123 | `recipes.filter.category` | 2 | `#fRcCat` | #227 `recipes.filter.category` | 和清冊同名 | 符合 |
| 124 | `recipes.filter.subtype.group` | 2 | `#gRcSub` | #228 `recipes.filter.subtype` | 清冊一列拆成多個元素 | 符合 |
| 125 | `recipes.filter.subtype` | 2 | `#fRcSub` | #228 `recipes.filter.subtype` | 和清冊同名 | 符合 |
| 126 | `recipes.filter.npc` | 2 | `#fRcNpc` | #229 `recipes.filter.npc` | 和清冊同名 | 符合 |
| 127 | `recipes.sort` | 2 | `#fRcSort` | #230 `recipes.filter.sort` | 改名 | 符合 |
| 128 | `bosses.view.wrap` | 2 | `#bWrap` | #259 `bosses.view.section` | 清冊一列拆成多個元素 | 符合 |
| 129 | `report.view.wrap` | 2 | `#rWrap` | #264 `report.view` | 清冊一列拆成多個元素 | 符合 |
| 130 | `jmfix.view.wrap` | 2 | `#jfWrap` | #311 `jmfix.wrap` | 改名 | 符合 |
| 131 | `about.view.wrap` | 2 | `#aWrap` | #301 `about.view` | 清冊一列拆成多個元素 | 符合 |
| 132 | `changelog.view.wrap` | 2 | `#clWrap` | #306 `changelog.view` | 清冊一列拆成多個元素 | 符合 |
| 133 | `cwin.head` | 2 | `#cwHead` | #55 `cwin.window` | 清冊一列拆成多個元素 | 符合 |
| 134 | `cwin.close` | 2 | `#cwX` | #55 `cwin.window` | 清冊一列拆成多個元素 | 符合 |
| 135 | `cwin.body` | 2 | `#cwBody` | #55 `cwin.window` | 清冊一列拆成多個元素 | 符合 |
| 136 | `floatmap.head` | 2 | `#rwHead` | #53 `floatmap.window` | 清冊一列拆成多個元素 | 符合 |
| 137 | `floatmap.zoom-in` | 2 | `#rwIn` | #53 `floatmap.window` | 清冊一列拆成多個元素 | 符合 |
| 138 | `floatmap.zoom-out` | 2 | `#rwOut` | #53 `floatmap.window` | 清冊一列拆成多個元素 | 符合 |
| 139 | `floatmap.zoom-fit` | 2 | `#rwFit` | #53 `floatmap.window` | 清冊一列拆成多個元素 | 符合 |
| 140 | `floatmap.close` | 2 | `#rwX` | #53 `floatmap.window` | 清冊一列拆成多個元素 | 符合 |
| 141 | `floatmap.body` | 2 | `#rwBody` | #53 `floatmap.window` | 清冊一列拆成多個元素 | 符合 |
| 142 | `floatmap.svg` | 2 | `#rwSvg` | #53 `floatmap.window` | 清冊一列拆成多個元素 | 符合 |
| 143 | `report.subtabs.data` | 3 | `.csub a[data-sub="data"]` | #267 `report.subtabs` | 清冊一列拆成多個元素 | 符合 |
| 144 | `report.subtabs.feedback` | 3 | `.csub a[data-sub="feedback"]` | #267 `report.subtabs` | 清冊一列拆成多個元素 | 符合 |
| 145 | `report.data.panel` | 3 | `#rData` | #268 `report.data.panel` | 和清冊同名 | 符合 |
| 146 | `report.feedback.panel` | 3 | `#rFeedW` | #269 `report.feedback.panel` | 和清冊同名 | 符合 |
| 147 | `report.feedback.panel.body` | 3 | `#rFeed` | #269 `report.feedback.panel` | 清冊一列拆成多個元素 | 符合 |
| 148 | `report.form.go-button` | 3 | `#formGo` | #270 `report.form.go-button` | 和清冊同名 | 符合 |
| 149 | `report.queue.list` | 3 | `#qCard` | #273 `report.queue.list` | 和清冊同名 | 符合 |
| 150 | `report.queue.list.items` | 3 | `#qL` | #273 `report.queue.list` | 清冊一列拆成多個元素 | 符合 |
| 151 | `report.done.list` | 3 | `#doneL` | #274 `report.done.list` | 和清冊同名 | 符合 |
| 152 | `report.feedback.idea-button` | 3 | `#ideaGo` | #278 `report.feedback.idea-button` | 和清冊同名 | 符合 |
| 153 | `report.feedback.bug-button` | 3 | `#rFeed a[href*="template=5-bug.yml"]` | #279 `report.feedback.bug-button` | 和清冊同名 | 符合 |
| 154 | `report.feedback.idea-queue` | 3 | `#ideaQ` | #280 `report.feedback.idea-queue` | 和清冊同名 | 符合 |
| 155 | `report.feedback.ideas` | 3 | `#ideaL` | #281 `report.feedback.ideas` | 和清冊同名 | 符合 |
| 156 | `report.feedback.github-list` | 3 | `#fbL` | #282 `report.feedback.github-list` | 和清冊同名 | 符合 |
| 157 | `report.jmpack.howto` | 3 | `#jmHow` | #284 `report.jmpack.howto` | 和清冊同名 | 符合 |
| 158 | `report.jmpack.folder-picker` | 3 | `#jmPick` | #285 `report.jmpack.folder-picker` | 和清冊同名 | 符合 |
| 159 | `report.jmpack.folder-picker.input` | 3 | `#jmDir` | #285 `report.jmpack.folder-picker` | 清冊一列拆成多個元素 | 符合 |
| 160 | `report.jmpack.download` | 3 | `#jmDl` | #286 `report.jmpack.download` | 和清冊同名 | 符合 |
| 161 | `report.jmpack.note` | 3 | `#jmDlNote` | #287 `report.jmpack.note` | 和清冊同名 | 符合 |
| 162 | `report.jmpack.output` | 3 | `#jmOut` | #288 `report.jmpack.output` | 和清冊同名 | 符合 |
| 163 | `jmfix.root` | 3 | `#jmFix` | #312 `jmfix.root` | 和清冊同名 | 符合 |
| 164 | `jmfix.layout.side` | 3 | `#jfSide` | #314 `jmfix.layout.side` | 和清冊同名 | 符合 |
| 165 | `jmfix.restore` | 3 | `#jfRestore` | #318 `jmfix.restore` | 和清冊同名 | 符合 |
| 166 | `jmfix.reset` | 3 | `#jfReset` | #319 `jmfix.reset` | 和清冊同名 | 符合 |
| 167 | `jmfix.kept` | 3 | `#jfKept` | #320 `jmfix.kept` | 和清冊同名 | 符合 |
| 168 | `jmfix.tool.dir` | 3 | `#jmFixDir` | #322 `jmfix.tool.dir` | 和清冊同名 | 符合 |
| 169 | `jmfix.tool.state` | 3 | `#jmFixState` | #323 `jmfix.tool.state` | 和清冊同名 | 符合 |
| 170 | `jmfix.tool.out` | 3 | `#jmFixOut` | #324 `jmfix.tool.out` | 和清冊同名 | 符合 |
| 171 | `jmfix.tool.note` | 3 | `#jmFixNote` | #325 `jmfix.tool.note` | 和清冊同名 | 符合 |
| 172 | `jmfix.tool.list` | 3 | `#jmFixList` | #326 `jmfix.tool.list` | 和清冊同名 | 符合 |
| 173 | `jmfix.tool.download` | 3 | `#jmFixDl` | #327 `jmfix.tool.download` | 和清冊同名 | 符合 |
| 174 | `jmfix.left-note` | 3 | `#jfLeft` | #313 `jmfix.layout.steps` | 更正後改名 | 符合 |
