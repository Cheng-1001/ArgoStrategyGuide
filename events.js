/* Limited-time events shown on the site. Source: official news (saominecraft.com/news), facts only, text rewritten in Chinese.
   dungeons: event dungeons listed first in the 地下城 tab on every floor (no coordinates yet: the announcement has none).
   eqPatch: balance changes announced in the news before the official item catalogue is updated
            (only items whose name AND "before" values match the catalogue; user 2026-11-05: 公告有調整就先修，不用等圖鑑).
   Keep item / monster / NPC names in English as written in the announcement. */
window.SAO_EVENTS = {
 dungeons: [{
  id: "souls",
  n: "Sanctuary of Souls",
  zh: "萬聖節活動地下城",
  ev: "萬聖節活動（2026，11/5 01:00 台灣時間開始、11/15 結束）",
  src: { title: "Halloween: the Sanctuary of Souls opens its doors", url: "https://saominecraft.com/news/halloween-le-sanctuaire-des-ames-ouvre-ses-portes", date: "2026-11-04" },
  players: "1～4 人",
  bosses: [
   ["Cursed Valdor", "守在儀式法陣旁"],
   ["Skeleton Colossus", "等級 30，坐在王座上的最終首領，這次活動最強的敵人"]
  ],
  chest: ["每位玩家必得 萬聖節禮物（Halloween Gift）", "30% 機率得到 幽靈水晶（Spectral Crystal）（萬聖節轉蛋的免費貨幣；11/6 維護由 10% 提高）"],
  zones: [
   { n: "1", mobs: ["Blind Jaw", "Varagor", "Stonehorn"], leader: "Svarg the Ash Eater", frag: "靈魂碎片（Soul Shard）" },
   { n: "2", mobs: ["Hafu Demon", "Magic Demon", "Rogue Demon"], leader: "Warlock Imp", frag: "儀式靈質（Ritual Ectoplasm）" },
   { n: "3", mobs: ["Imp Minion", "Armored Imp", "Cursed Valdor"], leader: "the Archdemon", frag: "永恆之影（Eternal Shadow）" }
  ],
  fragRate: "一般惡魔 3%、菁英 8%、首領（Svarg、Warlock Imp）必掉、the Archdemon 掉 1～2 個。每個惡魔區只掉自己那一種碎片，三區都要去。",
  key: { n: "靈魂聖所鑰匙", npc: "Halloween Exchanger", where: "地下城告示牌旁邊", mats: [["靈魂碎片", 1], ["儀式靈質", 1], ["永恆之影", 1]], note: "進場時消耗" },
  loop: ["在三個惡魔區打出三種碎片", "到 Halloween Exchanger 換鑰匙，打通 Sanctuary of Souls", "寶箱有機率給 幽靈水晶，3 個可以抽一次萬聖節轉蛋", "轉蛋抽到 黑暗贈禮南瓜（Dark Gift Pumpkin），拿去 Halloween Forge 換武器"],
  forge: {
   npc: "Halloween Blacksmith",
   rows: [
    ["Flayed Blade", "戰士、刺客", 5, null],
    ["Butcher Cleaver", "戰士", 5, 10],
    ["Gore Parasite Greatsword", "戰士", 5, 10],
    ["Infernal Crucible", "戰士", 5, null],
    ["Blunderbuss of the Outer Gods", "弓箭手", 5, 10],
    ["Twinflame Scepter", "法師", 5, null],
    ["Staff of Wandering Souls", "法師", 5, 10],
    ["Scepter of the Risen Dead", "薩滿", 5, 8]
   ],
   extra: "Grappling Hook、Grappling Anchor（限弓箭手）各 3 個 黑暗贈禮南瓜。",
   lvNote: "需求等級是同一篇公告的平衡調整（原本都是 13）；Blunderbuss of the Outer Gods 的第 3 招傷害 20 → 5。另外 Archdemon Blade 需求等級 13 → 10。空白＝公告沒寫。"
  },
  // the game's Dungeons window (owner's screenshots 2026-11-05 19:06): same block as the floor dungeons (dgInfoHTML)
  dg: { date: "2026-11-05", boss: "Skeleton Colossus", bossZh: "骷髏巨像", key: "靈魂聖所鑰匙（Key to the Sanctuary of Souls；遊戲寫在「Board - Sanctuary of Souls」製作）",
        modes: ["Easy", "Initiate", "Hard", "Integrity"],
        easy: [["時間限制", "60 分鐘"], ["失敗時", "送回原處（Sent back if you fall）"], ["人數", "1～4 人"], ["建議等級", "13 級以上"], ["最快紀錄", "2:02"]],
        loot: [["Skeletal Sword", "Skeleton Warrior", 0.5], ["回響鬼火", null, 1], ["幽靈水晶", null, 30], ["Bone Dust", "Skeleton Warrior", 70], ["Skeleton Bone", "Skeleton Warrior", 75], ["Soul of the Ruins", "Skeleton Warrior", 80], ["萬聖節禮物", null, 100]] },   // 2026-11-13: game window (owner 11/12 21:28): 7 items; Skeleton Bone 75% (was 15%)
  notes: ["11/6 維護（官方公告〈Halloween: fixes, balancing and a new weapon exchange〉）：Skeleton Colossus 生命 10,000 → 5,000、傷害 45 → 35，打擊範圍變大、不再鎖畫面；Cursed Valdor（3,000 → 2,100）和 the Archdemon（1,000）的生命和傷害少 30%，其他萬聖節惡魔也變弱；6 個萬聖節終極技能卷軸冷卻 8 小時 → 1 小時；Halloween Forge 買之前會顯示武器完整數值。",
          "新 NPC Halloween Weapon Merchant（在 Halloween Exchanger 旁邊）：舊的萬聖節武器 1 把＋黑暗贈禮南瓜 2 個（原本要 5 個）換一把自己職業的 Forge 新武器。",
          "活動期間（官方 Discord）：11/4 晚上 6 點巴黎時間（台灣 11/5 01:00）開放 Backrooms 和免費碎片；轉蛋、Echoes of Aincrad 戰鬥夥伴、裝備兌換、新怪物區和地下城在之後幾小時逐步開放；活動 11/15 結束。因伺服器停機兩天延後，補償：兌換碼 OVH2029（2,000 Triggiums）、Heroic Pass 延長 5 天、十月終極技能包延長 2 天。","Title: Pumpkin King（稱號）：戴著時 +15 生命、+3 防禦；使用後在稱號選單解鎖，已經有的不要再用（拍賣場提示，站長 2026-11-05 截圖）。",
          "活動廣場在起始之城的競技場，約 X 1760 · Z 4275（站長 11-12 截圖推算：站在 X 1771 Z 4275 往西看，NPC 和轉蛋機台都在西邊約 8～12 格；只有一個方向的截圖，約 ±5 格）：Shard Keeper（右鍵領每日碎片）、Halloween Exchanger（Échangeur d'Halloween）、Halloween Blacksmith、Echoes of Aincrad 和 Sanctuary of Souls 的入口告示牌（右鍵進入地下城）都在這一帶。",
          "Cursed Jewel（糖果）：30 分鐘內 HP +15、防禦 +5、魔法傷害 +5%；所有 Reapkin 糖果共用 60 秒冷卻。",
          "Reapkin King's Lollipop（糖果）：30 分鐘內攻擊傷害 +8%、魔法傷害 +6%、HP +15、速度 +0.03；所有 Reapkin 糖果共用 60 秒冷卻。道具分頁也查得到。",
          "永恆之影：三種鑰匙碎片之一，說明寫「三個合起來在地下城告示牌鍛造鑰匙」。幽靈水晶：萬聖節之夜迷失靈魂起舞的水晶（轉蛋貨幣）。",
          "女巫的魔法書（Witch's Grimoire，萬聖節轉蛋）＝「萬聖節魔法大釜配方」，共 10 種（站長 2026-11-08 截圖）：一開始就會 Ember Elixir、Mine Glow、Sylvan Harmony 三種，其他 7 種要找到配方卷軸，書上的線索（本站改寫）是：廢墟的幽靈、沼澤的巨大史萊姆、狗頭人領主王座後面的洞穴、高地的雄鹿、墮落者迷宮區裡的聲音、冰霜元素看守的冰中卷軸、Geldorack 地底的石封卷軸。魔法大釜每小時充能 1 次、最多存 1 次。Mine Glow：礦石的光會透出岩石（24 格內），加上夜視，持續 3 分鐘。"],
  soon: ["現有武器升級成第 2 層版本：公告寫「明天晚上」開放（法國時間 11/5 晚上），要先通關第 2 層才能用，NPC 會一直在，不用急。",
         "舊的萬聖節武器換成新武器：同樣是「明天晚上」開放。"]
 }],
 eqPatch: {
  // 2026-11-30: source changed to the 2026-11-29 announcement (stat rework of 74 accessories/artifacts, user 2026-11-30「D-1 A」「D-2 A」).
  // Only items whose announced old values match the catalogue are here (the 11/4 rule); items with in-game stats (gamestats.js) keep the screenshot values.
  // 1484 / 1405 / 1406 are the earlier 11/4 announcement (Halloween: the Sanctuary of Souls opens its doors); their note says so.
  src: { title: "Patch note: accessories reorganised, fixes and the end of Black Friday", url: "https://saominecraft.com/us/news/patch-note-accessoires-reorganises-correctifs-et-fin-du-black-friday", date: "2026-11-29" },
  items: {
   "1484": { en: "Corrupted Mask", set: { "Max Health": -20, "Skill Damage": 3, "Critical Strike Chance": 3, "Critical Strike Power": 3, "Skill Critical Strike Chance": 3, "Skill Critical Strike Power": 3, "Weapon Damage": 3 },
             note: "這件是 11/4 公告〈Halloween: the Sanctuary of Souls opens its doors〉的調整，不是 11/29 那篇。公告寫的調整前數值是 5（HP −50 相同），官網圖鑑是 10；調整後的數值以公告為準。" },
   "1405": { en: "Necromancer's Mask", set: { "Max Health": 45, "Defense": 10 },
             note: "這件是 11/4 公告〈Halloween: the Sanctuary of Souls opens its doors〉的調整，不是 11/29 那篇。" },
   "1406": { en: "Lunar Dragon Mask", set: { "Max Health": 45, "Defense": 10, "Critical Strike Chance": 0, "Skill Critical Strike Power": 5 },
             note: "這件是 11/4 公告〈Halloween: the Sanctuary of Souls opens its doors〉的調整，不是 11/29 那篇。" },
   "1298": { en: "Occult Amulet", set: {"Attack Speed":  0.3, "Cooldown Reduction":  5, "Critical Strike Chance":  0, "Max Health":  10, "Skill Critical Strike Chance":  0},
             note: "公告另外新增攻擊傷害 +5（網站的數值欄還不能用公告改攻擊傷害，先寫在這裡）。" },
   "1333": { en: "Corrupted Draconic Amulet", set: {"Cooldown Reduction":  10, "Skill Critical Strike Chance":  0, "Skill Critical Strike Power":  10, "Spell Vampirism":  -1} },
   "1345": { en: "Spectral Boots", set: {"Critical Strike Chance":  0, "Critical Strike Power":  6, "Damage Reduction":  -20, "Physical Damage":  5} },
   "1475": { en: "Mask of the Corrupted Rift", set: {"Skill Critical Strike Chance":  0, "Skill Critical Strike Power":  5} },
   "1495": { en: "Taurus Hat", set: {"Cooldown Reduction":  0, "Magic Damage":  10} },
   "1496": { en: "Taurus Talisman", set: {"Cooldown Reduction":  0, "Defense":  15} },
   "1508": { en: "Simple Boots", set: {"Magic Damage":  -75, "Physical Damage":  -75, "Projectile Damage":  -75},
             note: "11/4 公告曾調成 -15%（網站原本照它顯示）；11/29 公告寫調整前 -90%、調整後 -75%，照最新的公告（站長 2026-11-30）。" },
   "1509": { en: "Superior Boots", set: {"Magic Damage":  -75, "Physical Damage":  -75, "Projectile Damage":  -75},
             note: "11/4 公告曾調成 -20%（網站原本照它顯示）；11/29 公告寫調整前 -90%、調整後 -75%，照最新的公告（站長 2026-11-30）。" },
   "1510": { en: "Adventurer's Boots", set: {"Magic Damage":  -75, "Physical Damage":  -75, "Projectile Damage":  -75} },
   "1511": { en: "Explorer's Boots", set: {"Magic Damage":  -75, "Physical Damage":  -75, "Projectile Damage":  -75},
             note: "11/4 公告曾調成 -25%，站長 11/20 遊戲截圖也是 -25%（移動速度 +40%）；11/29 公告寫調整前 -90%、調整後 -75%，照最新的公告（站長 2026-11-30）。" },
   "1512": { en: "Pioneer's Boots", set: {"Magic Damage":  -50, "Physical Damage":  -50, "Projectile Damage":  -50},
             note: "站長 11/16 遊戲截圖是 -30%（移動速度 +50%、等級 16）；11/29 公告寫調整前 -90%、調整後 -50%，照最新的公告（站長 2026-11-30）。" },
   "1513": { en: "Goblin Boots", set: {"Damage Reduction":  -20} },
   "1514": { en: "Orcish Boots", set: {"Critical Strike Chance":  0, "Damage Reduction":  -20, "Max Health":  15},
             note: "公告另外把攻擊傷害從 6 改成 7（網站的數值欄還不能用公告改攻擊傷害，先寫在這裡）。" },
   "1515": { en: "Boots of the Tribe", set: {"Critical Strike Chance":  0, "Damage Reduction":  -20, "Lifesteal":  3.5},
             note: "公告另外把攻擊傷害從 7 改成 8（網站的數值欄還不能用公告改攻擊傷害，先寫在這裡）。" },
   "1516": { en: "Boots of the Woods", set: {"Cooldown Reduction":  0, "Damage Reduction":  -20, "HEAL_BONUS":  5, "Max Mana":  5} },
   "1517": { en: "Boots of the Wood Fangs", set: {"Cooldown Reduction":  0, "Damage Reduction":  -20, "HEAL_BONUS":  6, "Max Mana":  8} },
   "1518": { en: "Misty Boots", set: {"Critical Strike Chance":  0, "Damage Reduction":  -20, "Physical Damage":  3.5} },
   "1519": { en: "Boots of the Misty Fangs", set: {"Attack Speed":  0.3, "Critical Strike Chance":  0, "Damage Reduction":  -20, "Lifesteal":  3, "Physical Damage":  5} },
   "1520": { en: "Sylvan Boots", set: {"Damage Reduction":  -20} },
   "1521": { en: "Boots of the Dark Woods", set: {"Damage Reduction":  -20} },
   "1523": { en: "Luminescent Boots", set: {"Critical Strike Chance":  0, "Damage Reduction":  -20} },
   "1525": { en: "Spider Web Boots", set: {"Damage Reduction":  -20, "Max Mana":  8} },
   "1526": { en: "Boots of the Web", set: {"Damage Reduction":  -20, "Mana Regeneration":  0.3} },
   "1530": { en: "Amethyst Boots", set: {"Cooldown Reduction":  0} },
   "1539": { en: "Cloak of the Wood Fangs", set: {"Cooldown Reduction":  0, "HEAL_BONUS":  5, "Magic Damage":  -2.5, "Max Mana":  8} },
   "1541": { en: "Cloak of the Misty Fangs", set: {"Attack Speed":  0.3, "Critical Strike Chance":  0, "Stamina Regeneration":  -0.3} },
   "1543": { en: "Belt of the Tribe", set: {"Critical Strike Chance":  0, "Max Stamina":  -2, "Physical Damage":  5, "Stamina Regeneration":  0.5} },
   "1544": { en: "Goblin Orb", set: {"Magic Damage":  10, "Max Mana":  5, "Skill Critical Strike Chance":  0},
             note: "魔法傷害、最大魔力照 12/12 公告〈The Christmas event has arrived in Aincrad〉（4%→10%、-10→+5）；11/29 公告曾改成 5%、-5，但 12/12 公告寫的調整前數值是官網圖鑑的 4%、-10。技能爆擊率拿掉是 11/29 公告的調整，12/12 公告沒有提到，維持拿掉。" },
   "1547": { en: "Mask of the Web", set: {"Attack Speed":  -0.2, "Mana Regeneration":  1.2, "Max Mana":  15} },
   "1548": { en: "Talisman of the Web", set: {"Attack Speed":  0.1, "Cooldown Reduction":  0, "Magic Damage":  2, "Max Health":  15, "Skill Critical Strike Chance":  0, "Skill Critical Strike Power":  5} },
   "1554": { en: "Thief's Mask", set: {"Critical Strike Chance":  0, "Dodge Rating":  5, "Lifesteal":  1, "Max Health":  5},
             note: "公告另外新增攻擊傷害 +5（網站的數值欄還不能用公告改攻擊傷害，先寫在這裡）。" },
   "1557": { en: "Occult Grimoire", set: {"Magic Damage":  15, "Mana Regeneration":  0.5, "Skill Critical Strike Chance":  0} },
   "1562": { en: "Occult Boots", set: {"Attack Speed":  0.2, "Cooldown Reduction":  0, "Damage Reduction":  -10} },
   "1621": { en: "Bracelet of the Web", set: {"Skill Critical Strike Chance":  0, "Skill Critical Strike Power":  4} },
   "1622": { en: "Spectral Bracelet", set: {"Movement Speed":  0, "Stamina Regeneration":  0.3} },
   "1625": { en: "Bracelet of Faint Corruption", set: {"Critical Strike Chance":  0, "Dodge Rating":  3, "Stamina Regeneration":  0.6} },
   "2522": { en: "Corrupted Draconic Ring", set: {"Critical Strike Chance":  7.5, "Magic Damage":  10, "Skill Critical Strike Chance":  3},
             note: "照 12/12 公告〈The Christmas event has arrived in Aincrad〉：爆擊率 10%→7.5%，新增魔法傷害 +10%、技能爆擊率 +3%。11/29 公告曾把爆擊率改成 8%，但 12/12 公告寫的調整前數值是官網圖鑑的 10%。" },
   // 2026-12-20: 12/12 announcement (balancing since December 4, 10 floor-3 items + 1 skill); user 2026-12-20 「照公告改」 for 2074 / 1527 (gamestats removed)
   "2074": { en: "Ferocious Gloves", set: {"Attack Speed":  0.1, "Movement Speed":  0},
             note: "這件是 12/12 公告〈The Christmas event has arrived in Aincrad〉的「12 月 4 日以來的平衡調整」，不是 11/29 那篇。公告另外把攻擊傷害從 10 改成 5（網站的數值欄還不能用公告改攻擊傷害，先寫在這裡）。站長 11/12 遊戲截圖是調整前的數值（攻擊傷害 10、攻擊速度 0.2/秒、移動速度 +3.5%），照公告改（站長 2026-12-20）。11/29 公告曾把攻擊速度改成 0.3/秒、拿掉移動速度；12/12 公告寫的調整前攻擊速度是 0.2/秒，攻擊速度照 12/12，移動速度維持 11/29 的拿掉。" },
   "1527": { en: "Black Boots", set: {"Damage Reduction":  -10, "Magic Damage":  10, "Mana Regeneration":  0.5, "Skill Critical Strike Chance":  0},
             note: "這件是 12/12 公告〈The Christmas event has arrived in Aincrad〉的「12 月 4 日以來的平衡調整」，不是 11/29 那篇。傷害減免 -25%→-10%、魔法傷害 4.5%→10%。站長 11/7 遊戲截圖是調整前的數值，照公告改（站長 2026-12-20）。11/29 公告曾改成傷害減免 -20%、魔法傷害 5%；12/12 公告寫的調整前數值是 -25%、4.5%，這兩項照 12/12。魔力恢復 0.5/秒、拿掉技能爆擊率是 11/29 公告的調整，12/12 公告沒有提到，維持。" },
   "1326": { en: "Goblin Amulet", set: {"Magic Damage":  8},
             note: "這件是 12/12 公告〈The Christmas event has arrived in Aincrad〉的「12 月 4 日以來的平衡調整」，不是 11/29 那篇。魔法傷害 3%→8%；公告另外把攻擊傷害從 8 改成 5（網站的數值欄還不能用公告改攻擊傷害，先寫在這裡）。" },
   "1564": { en: "Wolf Tooth Knife", set: {"Attack Speed":  0.1},
             note: "這件是 12/12 公告〈The Christmas event has arrived in Aincrad〉的「12 月 4 日以來的平衡調整」，不是 11/29 那篇。攻擊速度 0.2/秒→0.1/秒；公告另外把攻擊傷害從 10 改成 5（網站的數值欄還不能用公告改攻擊傷害，先寫在這裡）。" },
   "1469": { en: "Wolf Skull", set: {"Attack Speed":  0.1},
             note: "這件是 12/12 公告〈The Christmas event has arrived in Aincrad〉的「12 月 4 日以來的平衡調整」，不是 11/29 那篇。攻擊速度 0.2/秒→0.1/秒。" },
   "2068": { en: "Goblin Gloves", set: {"Magic Damage":  7},
             note: "這件是 12/12 公告〈The Christmas event has arrived in Aincrad〉的「12 月 4 日以來的平衡調整」，不是 11/29 那篇。魔法傷害 4%→7%。" },
   "2514": { en: "Goblin Ring", set: {"Magic Damage":  8, "Skill Critical Strike Chance":  5},
             note: "這件是 12/12 公告〈The Christmas event has arrived in Aincrad〉的「12 月 4 日以來的平衡調整」，不是 11/29 那篇。魔法傷害 6%→8%、技能爆擊率 4%→5%。" }
  },
  unmatched: "11/29 公告其他調整的物品沒有套用：調整前數值和官網圖鑑對不上的 14 件（失竊護符、寒冰手環、腐化裂隙腰帶、納拉克斯指環、公牛項鍊、阿斯特里歐斯手環、野性手套、鋁土礦耳環、黑盾、腐化面具、神祕短匕、神祕沙漏、神祕卷軸、盜賊手環），網站還沒有的 5 件（強盜幣、加利亞斯核心、無名之戒、赤狼手環、烏爾巴斯手套；公告的第 2 列微腐化手環＝網站「微腐化手環 (2)」、盜賊手環＝強盜飾品工坊的「盜賊手環 (2)」，數值都是站長 12/2 截圖的調整後數值；盜賊戒指、盜賊護符、盜賊手套、竊賊之靴也改用 12/2 截圖的遊戲數值，不在這裡），以及數值取自遊戲截圖的 9 件（契約之戒、群狼手套、雄鹿腰帶、膠質斗篷、被碾碎的鳥身女妖之戒、蜜色手環、純淨黑瑪瑙硬幣、凶猛手套、黑靴，等新截圖；凶猛手套、黑靴 12/20 起照 12/12 公告改）。11/4 公告的 Lostvayne、Rhitta、Ancient Wood Catalyst／Lantern 也還沒對到。12/12 公告（12 月 4 日以來的平衡調整）網站沒有套用的：古林催化器（Catalyst of the Ancient Woods，公告標「全新」，移動速度 +0.015；官網圖鑑沒有這件）、薩滿技能天罰（Tenbatsu，基礎魔力消耗 15→14；網站的技能資料沒有這個技能）。"
 }
};
