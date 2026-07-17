-- ============================================================
-- DIY 装机系统 数据库初始化脚本
-- 数据库: diy_pc
-- MySQL 8.0
-- ============================================================

-- 删除旧数据库（确保干净状态），然后重建
DROP DATABASE IF EXISTS diy_pc;
CREATE DATABASE diy_pc
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE diy_pc;

-- ============================================================
-- 1. 配件分类表
-- ============================================================
CREATE TABLE categories (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  name        VARCHAR(50)  NOT NULL COMMENT '分类名称',
  code        VARCHAR(30)  NOT NULL UNIQUE COMMENT '分类编码',
  icon        VARCHAR(50)  DEFAULT NULL COMMENT '图标',
  sort_order  INT          DEFAULT 0 COMMENT '排序',
  description VARCHAR(200) DEFAULT NULL COMMENT '描述',
  created_at  DATETIME     DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配件分类表';

-- ============================================================
-- 2. 配件表
-- ============================================================
CREATE TABLE components (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  category_id    INT          NOT NULL COMMENT '分类ID',
  name           VARCHAR(100) NOT NULL COMMENT '配件名称',
  brand          VARCHAR(50)  NOT NULL COMMENT '品牌',
  model          VARCHAR(100) DEFAULT NULL COMMENT '型号',
  price          DECIMAL(10,2) NOT NULL DEFAULT 0 COMMENT '价格(元)',
  power_watt     INT          DEFAULT 0 COMMENT '功耗(W)',
  stock          INT          DEFAULT 0 COMMENT '库存',
  socket         VARCHAR(30)  DEFAULT NULL COMMENT '接口类型(CPU/主板兼容性)',
  form_factor    VARCHAR(30)  DEFAULT NULL COMMENT '规格(主板/机箱兼容性)',
  image_url      VARCHAR(255) DEFAULT NULL COMMENT '图片地址',
  description    TEXT         DEFAULT NULL COMMENT '详细描述',
  is_active      TINYINT(1)   DEFAULT 1 COMMENT '是否上架',
  created_at     DATETIME     DEFAULT CURRENT_TIMESTAMP,
  updated_at     DATETIME     DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_comp_category FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE RESTRICT,
  INDEX idx_comp_category (category_id),
  INDEX idx_comp_brand (brand)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配件表';

-- ============================================================
-- 3. 装机方案表
-- ============================================================
CREATE TABLE builds (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  name         VARCHAR(100) NOT NULL COMMENT '方案名称',
  description  TEXT         DEFAULT NULL COMMENT '方案描述',
  total_price  DECIMAL(10,2) DEFAULT 0 COMMENT '总价(自动计算)',
  total_power  INT          DEFAULT 0 COMMENT '总功耗(自动计算)',
  created_at   DATETIME     DEFAULT CURRENT_TIMESTAMP,
  updated_at   DATETIME     DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='装机方案表';

-- ============================================================
-- 4. 方案配件关联表
-- ============================================================
CREATE TABLE build_items (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  build_id     INT NOT NULL COMMENT '方案ID',
  component_id INT NOT NULL COMMENT '配件ID',
  quantity     INT DEFAULT 1 COMMENT '数量',
  CONSTRAINT fk_bi_build FOREIGN KEY (build_id) REFERENCES builds(id) ON DELETE CASCADE,
  CONSTRAINT fk_bi_comp  FOREIGN KEY (component_id) REFERENCES components(id) ON DELETE RESTRICT,
  INDEX idx_bi_build (build_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='方案配件关联表';

-- ============================================================
-- 初始化分类数据
-- ============================================================
INSERT INTO categories (name, code, icon, sort_order, description) VALUES
('CPU 处理器',   'cpu',        'Cpu',         1, '中央处理器，电脑的核心计算单元'),
('主板',         'motherboard','Grid',        2, '连接所有配件的核心电路板'),
('内存',         'ram',        'Memory',      3, '运行内存，影响多任务能力'),
('显卡',         'gpu',        'Monitor',     4, '图形处理器，影响显示性能'),
('存储',         'storage',    'Files',       5, '硬盘存储，SSD/HDD'),
('电源',         'psu',        'Lightning',   6, '电源供应器，为整机供电'),
('机箱',         'case',       'Box',         7, '电脑外壳，容纳所有配件'),
('散热器',       'cooler',     'Fan',         8, 'CPU 散热，风冷/水冷');

-- ============================================================
-- 初始化配件示例数据
-- ============================================================

-- CPU
INSERT INTO components (category_id, name, brand, model, price, power_watt, stock, socket, description) VALUES
(1, 'Intel 酷睿 i5-13600KF', 'Intel', 'i5-13600KF', 1799.00, 181, 50, 'LGA1700', '14核20线程，睿频5.0GHz，性价比之选'),
(1, 'Intel 酷睿 i7-14700KF', 'Intel', 'i7-14700KF', 2899.00, 253, 30, 'LGA1700', '20核28线程，高性能游戏/生产力'),
(1, 'AMD 锐龙 R5 7600X',     'AMD',   'R5-7600X',    1499.00, 105, 40, 'AM5', '6核12线程，能效出色'),
(1, 'AMD 锐龙 R7 7800X3D',   'AMD',   'R7-7800X3D',  2599.00, 120, 25, 'AM5', '8核16线程，3D V-Cache 游戏神器');

-- 主板
INSERT INTO components (category_id, name, brand, model, price, power_watt, stock, socket, form_factor, description) VALUES
(2, '华硕 PRIME B760M-K',   '华硕(ASUS)', 'B760M-K',    899.00,  15, 35, 'LGA1700', 'mATX', '入门 B760，支持 DDR5'),
(2, '微星 MAG B760M MORTAR', '微星(MSI)',  'B760M-MORTAR',1299.00, 15, 28, 'LGA1700', 'mATX', '迫击炮，供电强劲'),
(2, '华硕 TUF B650-PLUS',    '华硕(ASUS)', 'B650-PLUS',   1499.00, 15, 20, 'AM5',     'ATX',  'TUF 军规，AM5 主板'),
(2, '微星 MAG B650M MORTAR', '微星(MSI)',  'B650M-MORTAR',1299.00, 15, 22, 'AM5',     'mATX', 'AM5 迫击炮，性价比之选');

-- 内存
INSERT INTO components (category_id, name, brand, model, price, power_watt, stock, description) VALUES
(3, '金士顿 FURY 16GB(8x2) DDR5-6000', '金士顿(Kingston)', 'KF560C36BBE-16',  499.00, 5, 60, 'DDR5 6000MHz，16GB 双通道'),
(3, '金士顿 FURY 32GB(16x2) DDR5-6000','金士顿(Kingston)', 'KF560C36BBE-32',  899.00, 6, 45, 'DDR5 6000MHz，32GB 双通道'),
(3, '芝奇 幻锋戟 16GB DDR5-6400',       '芝奇(G.Skill)',    'F5-6400J3239G16', 599.00, 5, 38, 'RGB 灯效，6400MHz 高频');

-- 显卡
INSERT INTO components (category_id, name, brand, model, price, power_watt, stock, description) VALUES
(4, '七彩虹 iGame RTX 4060 8GB',   '七彩虹(Colorful)', 'RTX4060-8GB',     2399.00, 170, 25, 'RTX 4060，1080P 游戏利器'),
(4, '微星 RTX 4060 Ti VENTUS 8G',  '微星(MSI)',        'RTX4060Ti-8G',    3199.00, 200, 18, 'RTX 4060 Ti，2K 游戏流畅'),
(4, '华硕 DUAL RTX 4070 SUPER 12G','华硕(ASUS)',       'RTX4070S-12G',    4899.00, 245, 12, 'RTX 4070 SUPER，2K 高画质'),
(4, '蓝宝石 RX 7800 XT 16G',       '蓝宝石(Sapphire)',  'RX7800XT-16G',    3899.00, 263, 15, 'AMD RX 7800 XT，16G 大显存');

-- 存储
INSERT INTO components (category_id, name, brand, model, price, power_watt, stock, form_factor, description) VALUES
(5, '三星 980 PRO 1TB NVMe SSD',  '三星(Samsung)',  '980PRO-1T',   699.00, 7, 70, 'M.2', 'PCIe4.0 高速固态，读速7000MB/s'),
(5, '西部数据 SN850X 2TB NVMe',   '西部数据(WD)',   'SN850X-2T',   1299.00, 7, 50, 'M.2', 'PCIe4.0 旗舰，2TB 大容量'),
(5, '铠侠 RC20 1TB SSD',          '铠侠(Kioxia)',   'RC20-1T',     459.00, 5, 80, 'M.2', 'PCIe3.0 性价比之选'),
(5, '希捷 Barracuda 2TB HDD',     '希捷(Seagate)',  'ST2000DM008', 399.00, 6, 55, '3.5', '2TB 机械硬盘，仓储盘');

-- 电源
INSERT INTO components (category_id, name, brand, model, price, power_watt, stock, form_factor, description) VALUES
(6, '航嘉 MVP K750 金牌全模组',   '航嘉(Huntkey)',   'MVP-K750',   599.00, 0, 40, 'ATX3.0', '750W 金牌全模组，ATX3.0'),
(6, '振华 HG850W 金牌全模组',     '振华(SuperFlower)','HG-850',     799.00, 0, 30, 'ATX3.0', '850W 金牌全模组，原生12VHPWR'),
(6, '海韵 FOCUS GX-850 金牌',     '海韵(Seasonic)',   'FOCUS-GX850',1099.00, 0, 22, 'ATX3.0', '850W 金牌全模组，10年质保');

-- 机箱
INSERT INTO components (category_id, name, brand, model, price, power_watt, stock, form_factor, description) VALUES
(7, '先马 趣造 II 黑色',          '先马(Sama)',       'QZ-II',      299.00, 0, 50, 'mATX', '紧凑型 mATX 机箱，海景房'),
(7, '联力 215R 黑色',             '联力(LianLi)',     'LANCOOL-215R',599.00, 0, 35, 'ATX',  'ATX 中塔机箱，散热优秀'),
(7, '酷冷至尊 NR200P',            '酷冷至尊(CoolerMaster)','NR200P',699.00, 0, 28, 'ITX',  'ITX 小钢炮机箱');

-- 散热器
INSERT INTO components (category_id, name, brand, model, price, power_watt, stock, socket, description) VALUES
(8, '利民 AK120 SE 单塔风冷',     '利民(Thermalright)', 'AK120-SE',    129.00, 0, 60, 'LGA1700/AM5', '5热管单塔，压制 i5'),
(8, '利民 PA120 双塔风冷',        '利民(Thermalright)', 'PA120',       179.00, 0, 55, 'LGA1700/AM5', '6热管双塔，压制 i7'),
(8, '九州风神 LS520 水冷',        '九州风神(DeepCool)', 'LS520',       499.00, 0, 30, 'LGA1700/AM5', '240 水冷，静音高效'),
(8, '恩杰 KRAKEN 360 水冷',       '恩杰(NZXT)',         'KRAKEN-360',  1299.00, 0, 15, 'LGA1700/AM5', '360 水冷，LCD 屏显');

-- ============================================================
-- 初始化示例装机方案
-- ============================================================
INSERT INTO builds (name, description, total_price, total_power) VALUES
('高性价比游戏主机', '1080P 高画质畅玩主流游戏', 7622.00, 376),
('2K 游戏生产力主机', '兼顾游戏与生产力，2K 高画质', 11295.00, 528);

-- 为第一个方案添加配件 (i5-13600KF + B760M-K + 16G内存 + RTX4060 + 980Pro + K750电源 + 215R机箱 + AK120散热)
INSERT INTO build_items (build_id, component_id, quantity) VALUES
(1, 1, 1),  -- CPU
(1, 5, 1),  -- 主板
(1, 9, 1),  -- 内存
(1, 13, 1), -- 显卡
(1, 17, 1), -- 存储
(1, 21, 1), -- 电源
(1, 25, 1), -- 机箱
(1, 28, 1); -- 散热

-- 为第二个方案添加配件 (i7-14700KF + B650-PLUS + 32G内存 + RTX4070S + SN850X + HG850电源 + 215R机箱 + LS520水冷)
INSERT INTO build_items (build_id, component_id, quantity) VALUES
(2, 2, 1),  -- CPU
(2, 7, 1),  -- 主板
(2, 10, 1), -- 内存
(2, 15, 1), -- 显卡
(2, 18, 1), -- 存储
(2, 22, 1), -- 电源
(2, 25, 1), -- 机箱
(2, 29, 1); -- 散热
