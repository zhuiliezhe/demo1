# 园区租赁管理系统功能手册

## 1. 系统概述 (System Overview)

本系统是一套专为园区运营设计的租赁管理平台，涵盖了客户管理、账单自动化、财务分析以及底层项目配置等全方位功能。系统采用现代化的 Web 架构，界面简洁，操作高效。

### 1.1 功能架构图 (Mind Map)

```mermaid
graph TD
    Root[园区租赁管理系统] --> Dashboard[数据概览 (Dashboard)]
    Root --> Business[业务管理]
    Root --> Settings[系统设置]

    Business --> Customer[客户档案管理]
    Business --> Bills[账单管理]
    Business --> Analysis[财务营收分析]

    Customer --> CustList[客户列表]
    Customer --> CustAdd[新增/编辑客户]

    Bills --> BillList[账单列表]
    Bills --> BillCreate[账单生成/录入]

    Analysis --> Charts[营收图表分析]

    Settings --> Projects[项目管理]
    Settings --> Buildings[楼宇管理]
    Settings --> Templates[模版文件管理]
    Settings --> Users[用户权限管理]

    Projects --> ProjList[项目列表]
    Projects --> ProjAdd[新增项目]

    Buildings --> BuildList[楼宇列表]
    Buildings --> BuildAdd[新增楼宇]

    Templates --> TempList[模版列表]
    Templates --> TempUpload[上传模版]

    Users --> UserList[用户列表]
    Users --> UserAdd[新增用户]
```

---

## 2. 核心功能模块详解

### 2.1 登录页 (Login)

系统访问入口，提供安全的用户身份验证。

![登录页面](manual_images/login_page.png)

* **功能点**:
  * 用户名/密码输入框。
  * "登录" 按钮：验证身份并跳转至首页。
  * 底部版权信息。

### 2.2 数据概览 (Dashboard)

登录后的首屏，直观展示园区核心运营数据。

![首页概览](manual_images/dashboard.png)

* **功能点**:
  * **顶部导航栏**: 显示当前登录用户（如 `admin_doc`），支持退出登录。
  * **左侧菜单栏**: 导航至各个业务模块。
  * **快捷入口**: 快速跳转至 "新增客户" 或 "生成账单"。
  * **数据卡片**: (示例) 展示当前项目数、总客户数、本月营收等关键指标（当前版本为快捷入口展示）。

---

### 2.3 客户档案管理 (Customer Management)

管理园区内的所有租户信息，是租赁业务的核心基础。

#### 2.3.1 客户列表

![客户列表](manual_images/customer_list.png)

* **界面元素**:
  * **查询栏**: 支持按客户名称、联系人进行模糊搜索。
  * **操作栏**: "新增客户" 按钮。
  * **数据表格**: 展示客户名称、联系人、电话、租赁状态（在租/退租）、当前合同周期等。
  * **行操作**: "编辑"、"查看详情"、"删除"。

#### 2.3.2 新增/编辑客户

![新增客户](manual_images/customer_add_dialog.png)

* **业务逻辑**: 用于录入新租户的详细签约信息。
* **字段说明**:
  * **基础信息**: 客户名称、联系人、联系电话。
  * **租赁信息**:
    * **所属项目/楼宇**: 下拉选择已配置的资产。
    * **房号/面积**: 输入具体的租赁单元信息。
    * **租赁周期**: 起租日期与结束日期。
    * **租金单价**: 元/平米/天。
    * **物业费单价**: 元/平米/月。
  * **合同规则**:
    * **递增设置**: 每年递增百分比（如 5%）。
    * **免租期**: 设置合同期内的免租天数。

---

### 2.4 账单管理 (Bill Management)

全生命周期的租金与物业费账单管理。

#### 2.4.1 账单列表

![账单列表](manual_images/bill_list.png)

* **界面元素**:
  * **筛选器**: 按客户、账单状态（未付/已付/逾期）、账单类型（租金/物业费/押金）筛选。
  * **功能按钮**: "生成账单"、"批量导出"。
  * **列表内容**: 账单编号、客户名称、费用类型、金额、账期、应收日期、实收日期、状态。

#### 2.4.2 生成账单

![生成账单](manual_images/bill_create_dialog.png)

* **功能说明**: 手动创建临时账单或补充账单。
* **字段说明**:
  * **选择客户**: 关联现有租户。
  * **费用类型**: 租金、物业费、电费、水费、其他。
  * **账单金额**: 输入具体数值。
  * **账单周期**: 费用归属的起止时间。
  * **应收日期**: 规定缴费截止日，逾期可能产生滞纳金（根据系统配置）。

---

### 2.5 财务营收分析 (Finance Analysis)

可视化的数据报表，辅助管理层决策。

![财务分析](manual_images/finance_analysis.png)

* **图表展示**:
  * **收入构成饼图**: 租金 vs 物业费 vs 其他收入占比。
  * **月度营收趋势图**: 折线图展示近 12 个月的收入变化。
  * **项目营收排名**: 柱状图对比不同项目的盈利能力。

---

## 3. 系统设置 (System Settings)

配置系统的基础数据，通常由管理员操作。

### 3.1 项目管理 (Project Management)

管理园区或资产包维度的数据。

#### 3.1.1 项目列表

![项目列表](manual_images/settings_project_list.png)

* 展示所有管理的项目名称、地址、总面积、在管状态。

#### 3.1.2 新增项目

![新增项目](manual_images/settings_project_add.png)

* **录入字段**: 项目名称（如 "数字创新园"）、项目地址、总建筑面积、负责人信息。

---

### 3.2 楼宇管理 (Building Management)

项目下的物理楼栋管理。

#### 3.2.1 楼宇列表

![楼宇列表](manual_images/settings_building_list.png)

* 层级结构：项目 -> 楼宇。展示楼宇编号、总层数、可租面积。

#### 3.2.2 新增楼宇

![新增楼宇](manual_images/settings_building_add.png)

* **录入字段**: 所属项目、楼宇名称（如 "A座"）、地上层数、地下层数。

---

### 3.3 模版文件管理 (Template Management)

管理合同模版与通知单模版。

#### 3.3.1 模版列表

![模版列表](manual_images/settings_template_list.png)

* 展示已上传的 Word/PDF 模版，支持下载和预览。

#### 3.3.2 上传模版

![上传模版](manual_images/settings_template_upload.png)

* **功能**: 支持拖拽上传文件，设置模版名称及适用业务类型（如 "租赁合同标准版"）。

---

### 3.4 用户权限管理 (User Management)

管理系统操作员及其权限。

#### 3.4.1 用户列表

![用户列表](manual_images/settings_user_list.png)

* 展示系统用户账号、真实姓名、角色（管理员/财务/运营）、状态（启用/禁用）。

#### 3.4.2 新增用户

![新增用户](manual_images/settings_user_add.png)

* **配置权限**:
  * **账号信息**: 用户名、默认密码。
  * **角色分配**: 勾选角色（Admin/Staff），决定其能看到的菜单项。
  * **数据权限**: (可选) 分配其负责的具体项目。

---
**文档生成时间**: 2026-01-06
