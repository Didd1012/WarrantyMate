# 上传 GitHub 与发布在线演示

本指南针对这个资料包中的实际目录和工作流。你需要自己的 GitHub 账号和一个仓库；本资料包没有代为创建仓库或完成远程部署。

## 一、先在本地确认项目可以运行

解压项目压缩包，进入包含 `index.html`、`package.json` 和 `src` 的 `warrantymate` 文件夹。在该目录打开终端：

```bash
npm test
npm start
```

打开 [http://localhost:4173](http://localhost:4173)。测试命令使用 Node 内置测试工具，应用没有必须安装的 npm 包。演示时可以在空白初始界面加载虚构数据。运行后用 `Ctrl+C` 关闭本地服务器。

压缩包是下载容器。上传源码时，上传解压后的文件与目录，使 `index.html` 位于仓库根目录；仅上传 ZIP 不会自动变成可浏览的网站。

## 二、创建空仓库

在 GitHub 新建仓库，例如命名为 `warrantymate`。需要公开开源时选择 Public。使用下面的 Git 方法时，不要在新建界面额外生成 README、许可证或 `.gitignore`，这些文件已经包含在本项目中；建立空仓库可避免首次推送时出现两份独立历史。

完整课程提交版包含学号，单独用于课程提交。仓库内的公开版报告保留作者署名、移除学号；原始访谈材料和用户上传的历史文件没有加入项目。公开仓库里的任何已提交文件都可被读取，Pages 工作流只部署应用文件并不会隐藏仓库中的其他文件。

## 三、方法 A：使用 Git 上传（推荐）

在项目根目录依次执行：

```bash
git init
git add .
git commit -m "Initial WarrantyMate HCI project"
git branch -M main
```

从刚创建的 GitHub 仓库页面复制真实 HTTPS 仓库地址。下面一行中的 `YOUR-USERNAME` 必须替换为你的用户名；若仓库名称不同，也替换末尾的 `warrantymate`：

```bash
git remote add origin https://github.com/YOUR-USERNAME/warrantymate.git
git push -u origin main
```

Git 会按本机已配置的方式进行登录。不要把登录令牌或密码写入项目文件。如果提交时提示缺少作者信息，可以在这个项目中设置你希望公开的提交署名及 GitHub 提供的隐私邮箱，再重新执行提交：

```bash
git config user.name "YOUR-NAME"
git config user.email "YOUR-GITHUB-NOREPLY-EMAIL"
git commit -m "Initial WarrantyMate HCI project"
```

这些值是你需要替换的占位符，并非本资料包预先知道的账户信息。若 `origin` 已存在，先执行 `git remote -v` 检查其目标；目标正确时直接推送，不要重复添加远程。

以后修改后的更新步骤是：

```bash
git add .
git commit -m "Describe the change"
git push
```

## 四、方法 B：通过网页上传

进入新仓库，使用上传文件功能，将项目根目录中的文件和子目录上传，确认列表中包含 `src/app.js`、`src/core.js`、`styles.css`、`index.html` 和 `package.json`。检查 `.github/workflows/ci.yml` 与 `.github/workflows/pages.yml` 也已上传；部分文件选择器默认不显示点开头的目录，需要主动开启显示或单独创建相同路径。

仓库根目录应直接显示项目 README。若所有文件被多套了一层 `warrantymate/`，运行工作流时会找不到根目录的 `package.json`。此时调整目录结构后再部署。

## 五、启用 GitHub Pages

1. 进入仓库 **Settings → Pages**。
2. 在 **Build and deployment** 中将 **Source** 选为 **GitHub Actions**。
3. 回到 **Actions**，打开 **Deploy to GitHub Pages** 工作流。
4. 选择 **Run workflow**，使用 `main` 分支运行；之后每次向 `main` 推送也会触发它。
5. 等待 `build` 和 `deploy` 两个任务完成，在部署结果或 Pages 设置页打开 GitHub 给出的真实网址。

本项目已提供工作流，不需要再生成一份同用途的模板。GitHub 对发布源的当前操作说明见[官方 Pages 文档](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)。

工作流执行 `npm test`，然后只将四个运行文件放入部署产物：

| 文件 | 部署用途 |
| --- | --- |
| `index.html` | 页面入口 |
| `styles.css` | 样式 |
| `src/app.js` | 界面交互 |
| `src/core.js` | 数据与日期规则 |

部署不会复制课程报告、原始资料或测试数据。所有引用使用相对路径，支持 GitHub 项目网站的仓库子路径。开发服务器脚本只用于本地运行，无需部署。权限和 `github-pages` 环境的说明见 [GitHub 自定义工作流文档](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)。

## 六、部署后检查

| 检查项 | 期望结果 |
| --- | --- |
| 首次打开网站 | 显示可操作的空白状态。 |
| 加载演示数据 | 仅在主动操作后出现虚构产品。 |
| 添加与刷新 | 同一网站、浏览器配置下记录仍存在。 |
| 搜索及筛选 | 结果与条件一致，可以清除条件。 |
| 导入错误文件 | 原数据保留，页面给出错误说明。 |
| 窄屏操作 | 页面可读，按钮可达，主要内容不需横向滚动。 |

本地 `localhost` 中已有的记录不会自动出现在部署网站中。如需迁移，先在本地导出 JSON，再打开部署网站导入并确认替换。

## 七、常见问题

| 现象 | 检查与处理 |
| --- | --- |
| `npm` 命令不存在 | 安装 Node.js，再重新打开终端；也可先用 Python 静态服务器查看应用。 |
| 页面空白且脚本未加载 | 使用 HTTP 服务；确认 `src` 文件已上传，路径大小写一致。 |
| 工作流找不到 `package.json` | 确认项目内容位于仓库根目录，而不是套在额外子目录中。 |
| Configure Pages 报错 | 先在 Settings → Pages 启用 GitHub Actions；检查自己是否具有设置权限。 |
| 默认分支不是 `main` | 将分支改为 `main`，或把 `pages.yml` 中的触发分支改为实际默认分支。 |
| 刚上传时 Pages 工作流失败 | 设置发布源后重新运行工作流，查看失败步骤的具体信息。 |
| 部署后“数据不见了” | 新网站与本地地址使用不同存储；使用 JSON 备份迁移。 |
| 网站没有邮件提醒 | 当前版本只提供打开应用时的提醒；这符合 P2 的首版范围。 |

CI 和 Pages 配置已作为文件提供。真正的远程构建与部署结果，以你上传后 GitHub Actions 显示的执行记录为准。
