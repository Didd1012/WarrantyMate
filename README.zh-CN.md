# WarrantyMate — 个人物品保修管理系统

**集中记录保修信息，清楚看见即将到期的产品。**

[English](README.md) · [GitHub 上传与部署指南](docs/github-upload.zh-CN.md) · [需求对应表](docs/requirements.md)

这是一个围绕用户体验与人机交互设计开展的单人课程项目。应用使用 HTML、CSS、JavaScript 和浏览器本地存储，包含可运行的界面、设计报告材料、需求追踪、测试和开源项目文档。

![WarrantyMate 保修状态总览界面](assets/screenshots/01-dashboard.png)

界面设计图中的产品为虚构演示数据，采用固定展示日期；实际应用根据当前设备日期更新保修状态。各图的制作方式与实际执行过的检查，以报告及验证记录中的说明为准。

## 已实现的主要功能

| 页面 | 功能 |
| --- | --- |
| Dashboard | 总览有效、即将到期、已过期记录，优先显示需要关注的产品。 |
| Add Product | 填写产品名称、类别、购买日期和保修月数，实时预览预计到期日；品牌、渠道、价格、备注为选填。 |
| My Products | 按名称搜索，组合类别与状态筛选，按到期时间排序。 |
| Warranty Details | 查看完整信息、编辑、调整单个产品的提醒天数、确认后删除。 |
| Backup & Restore | 导出 JSON 或 CSV；校验 JSON 文件、预览影响并确认替换后恢复。 |
| Design previews | 展示 P2 中 Level 2 的分类表单、时间线和首次使用指导设计。 |

提醒只在打开应用时显示。该版本不发送邮件，不做后台推送、不提供 OCR 或跨设备同步。计算出来的是预计到期日，实际保修资格以购买条款与商家或厂家认定为准。

## 快速启动

安装 Node.js 20 或以上版本，建议使用 Node.js 24。进入包含 `package.json` 的项目文件夹后执行：

```bash
npm start
```

然后打开 [http://localhost:4173](http://localhost:4173)。无需执行 `npm install`，运行应用和核心测试不依赖第三方 npm 包。终端保持运行；按 `Ctrl+C` 结束服务。

如果电脑已安装 Python，也可以执行：

```bash
python -m http.server 4173
```

请通过本地 HTTP 地址打开，避免直接双击 `index.html` 导致浏览器阻止 JavaScript 模块。以后访问时，应使用同一浏览器、同一地址与端口。`localhost`、`127.0.0.1`、不同端口及上线后的网址保存的是不同的数据。

## 推荐演示顺序

1. 首次访问为空白状态，主动选择加载演示数据。
2. 查看 Dashboard 的临期记录，打开某个产品详情。
3. 新增一个产品，观察预计到期日预览与保存反馈。
4. 在 My Products 输入名称，组合类别、状态筛选并清除筛选。
5. 修改某个产品的提醒天数，查看状态是否立即更新。
6. 导出 JSON 备份，再检查导入预览；只有明确确认替换才会覆盖原数据。
7. 尝试导入 `data/invalid-backup.json`，确认错误提示后原记录仍然存在。

`data/example-backup.json` 是可导入的虚构示例。其日期固定，实际状态会随访问日期改变。查看当前日期下的临期效果时，优先使用应用内的演示数据功能。

## 测试

```bash
npm test
```

核心测试覆盖日期边界、状态判断、输入校验、导入校验、筛选及导出等逻辑。浏览器验收项目见 [TESTING.md](docs/TESTING.md)。这些是软件验证，不能替代真人可用性测试；资料中没有编造新的受试者评分或完成时间。

## 上传 GitHub

将本文件所在文件夹里的内容作为仓库根目录上传。项目已包含 MIT 许可证、英文与中文 README、贡献说明、问题模板、自动测试和 GitHub Pages 工作流。

完整操作见 [GitHub 上传与部署指南](docs/github-upload.zh-CN.md)。项目可直接整理为 Git 仓库；本资料包没有替你创建远程仓库，也没有虚构在线演示地址。

## 设计报告

仓库内附[公开版设计报告](docs/report/design-report.md)与 [PDF](docs/report/design-report.pdf)。实际完成的代码与界面检查见[验证记录](docs/validation-results.md)，其中会明确区分已执行检查和待执行验证。

## 资料索引

| 文件 | 用途 |
| --- | --- |
| [requirements.md](docs/requirements.md) | P2 的 14 项 Level 1 需求、3 项 Level 2 设计与 13 个用例的对应关系。 |
| [design-system.md](docs/design-system.md) | 界面布局、状态、表单、交互反馈与可访问性设计。 |
| [data-model.md](docs/data-model.md) | 字段、JSON 格式、日期计算与导入规则。 |
| [usability-study.md](docs/usability-study.md) | 后续真人测试的任务、指标、同意说明与空白记录表。 |
| [PRIVACY.md](docs/PRIVACY.md) | 本地存储、备份与数据可见范围。 |
| [AI-ASSISTANCE.md](docs/AI-ASSISTANCE.md) | AI 在本阶段报告、实现和验证中的实际参与范围。 |
| [REFERENCES.md](docs/REFERENCES.md) | 设计与技术资料来源。 |

报告与界面沿用 P2 提供的两位访谈对象 P01、P02 的需求，但没有把这两次访谈写成新完成的原型测试。开源版报告不包含学号；含完整封面信息的课程提交版单独提供。

## 使用边界

数据保存在当前浏览器配置中。清理站点数据、切换浏览器或设备后不会自动迁移；建议用 JSON 导出备份。CSV 适合查看，不能导回恢复。保修记录没有账号权限或加密保险箱保护，请在私人设备使用，并根据需要保存备份。

原始项目代码和说明文档采用 [MIT License](LICENSE)，作者 Zhao Wendi（赵文帝）。Warracker 等相关作品仅用于比较和引用，不包含其源码。


## 设计图与复现说明

- [Design gallery](docs/design-gallery.html)
- [Reproduce the report and figures](docs/REPRODUCIBILITY.md)
- [Executed checks and remaining browser verification](docs/validation-results.md)
