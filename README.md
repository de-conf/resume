# 中文简历模板 · XeLaTeX

[查看简历 PDF](resume-zh.pdf) · [模板源码](resume-zh.tex) · [页眉与页脚](page-style.tex) · [构建流程](.github/workflows/ci.yml)

我的简历就是模板。**`resume-zh.tex` 是唯一主文件**，本地构建、Overleaf 和 GitHub Actions 共用这份正文。排版由 `resume.cls` 控制，页眉页脚在 `page-style.tex` 中设置。

| 命令 | 输出 | 适用场景 |
| --- | --- | --- |
| `make template` | `dist/resume-template.zip`、`dist/template/resume-zh.pdf` | 上传 Overleaf 或仅用 XeLaTeX 编译，无 MD5 行 |
| `make zh` | `resume-zh.pdf` | 使用仓库完整构建流程，末页显示文件自身的 MD5 |

## 上传到 Overleaf

1. 导入 `dist/resume-template.zip`，或新建空项目，只上传 [resume-zh.tex](resume-zh.tex)、[resume.cls](resume.cls)、[page-style.tex](page-style.tex) 和 [resume.jpg](resume.jpg)。
2. 主文件设为 `resume-zh.tex`，编译器选 **XeLaTeX**。上传包使用 TeX Live 自带字体，不需要 Python 或额外的构建脚本。
3. 修改 `\name{名}{姓}`、`\tagline`、`\keywords`、`\profile`、`\footerLeft` 和各节正文。替换 `resume.jpg`，或注释掉 `\photo{64pt}{resume.jpg}` 隐藏头像。

**分享前请检查个人信息。** ZIP 包含作者的真实简历与照片，不会自动匿名化。即使注释了 `\photo`，打包仍会包含 `resume.jpg`。不要把整个仓库上传到 Overleaf。

## 本地生成模板

在仓库根目录运行 `make template`。Ubuntu 上可以这样安装依赖并构建：

```bash
sudo apt-get install make zip latexmk texlive-xetex texlive-lang-chinese \
  texlive-latex-extra texlive-fonts-extra texlive-plain-generic
make template
```

解压后运行 `latexmk -xelatex resume-zh.tex` 即可独立编译。直接使用 `xelatex` 时至少编译两遍，使总页数生效。请修改仓库根目录的源文件，`dist/template/` 中的副本会在下次构建时更新。

## 定制页眉页脚

在 `\input{page-style}` 之后、`\begin{document}` 之前设置。已有的 `\footerLeft` 直接修改原定义。完整构建需要保留 `\lastPageNote` 中的 MD5 标记。

```tex
\renewcommand*{\firstPageTitle}{个人简历}
\renewcommand*{\runningTitle}{\resumeName}
\renewcommand*{\headerRight}{\resumeTagline}
\renewcommand*{\footerLeft}{\resumeName\quad\texttt{hello@example.com}}
\renewcommand*{\footerRight}{\thepage{} / \PreviousTotalPages}
```

首页左侧用 `\firstPageTitle`，续页改用 `\runningTitle`。右侧和页脚两端通用于所有页面。将某项设为 `{}` 即可隐藏。字号、颜色、分隔线和对齐方式集中在 `page-style.tex`。首页的头像和联系方式属于正文资料区，用 `\photo` 和 `\profile` 设置。

用 `\documentclass[zh,monochrome]{resume}` 可切换为黑白主题。没有 `md5-hashquine/build.py` 时，主文件会自动启用 `portable` 字体选项并省略 MD5 行。

## 完整构建与自动发布

### 1. 构建自己的 MD5 碰撞文件
需要先安装 HashClash v1.2b（Linux），并确保 `md5-hashquine/.cache/hashclash/bin` 下有 `md5_diffpathforward`、`md5_diffpathconnect` 等可执行文件。然后运行：

```bash
python3 md5-hashquine/generate.py
python3 -B md5-hashquine/card.py --install
```

`generate.py` 会按顺序计算 512 组 UniColl 碰撞并写入 `md5-hashquine/.cache/hashclash/work/progress.bin`；`card.py --install` 会校验前缀并把结果安装为 `md5-hashquine/optimized.pdf`，同时记录 SHA-256 到 `md5-hashquine/optimized.sha256`。计算耗时较长，断点不能在不同机器之间合并。

### 2. 使用预计算模板快速生成
仓库已保存个人构建的 `md5-hashquine/optimized.pdf`，直接运行即可：

```bash
make zh
python3 md5-hashquine/build.py --check resume-zh.pdf
md5sum resume-zh.pdf
```

构建时会校验 `optimized.pdf` 的 SHA-256，不再请求上游发布页。`make zh` 通过 `.latexmkrc` 在 XeLaTeX 编译后处理末页，不能用单次 `xelatex` 代替。请保留 `\lastPageNote` 中的 `/ResumeHash MP` 标记。末页 MD5 是自引用演示，不是数字签名，不能证明文件来源或防止恶意篡改。

个人版另需 IBM Plex Serif、IBM Plex Mono、Font Awesome 5 Free 和 Brands、Fontconfig、Python 3.13 及 pip。中文优先使用思源宋体 SC，未安装时使用 Noto Serif CJK SC。CI 从 Ubuntu 安装 `fonts-ibm-plex` 和 `fonts-noto-cjk`，从 TeX Live 注册 Font Awesome 5，不再从个人仓库下载字体。不同字体版本可能造成换行差异。首次构建需联网安装 Python 依赖，安装目录为 `md5-hashquine/.cache/`。

Push 和 Pull Request 都会检查代码，验证同一份简历的独立编译和完整构建。只有推送到 `master` 且简历源码或构建依赖发生变化时，发布任务才会将通过测试的 `resume-zh.pdf` 提交回仓库。仅修改 README 不会触发 PDF 回写。

### 为什么有两次 checkout？

`actions/checkout@…` 中 `@` 后面的 SHA 固定的是 **GitHub 官方工具的代码版本**，其对应的版本号写在行尾。它不会把简历锁定到某次历史提交。工作流默认检出本次推送的提交或 PR 的合并结果。

- **构建与验证**：只读。仅在 `master` 推送时拉取完整历史（`fetch-depth: 0`），用来查找机器人上次发布的版本；其他情况只取当前版本。
- **发布个人简历**：另一台运行器没有上一步的工作目录，因此再次检出。只有这一步所在的任务拥有写权限，且只下载本次测试通过的 PDF，不重新执行构建脚本。

固定 SHA 防止版本漂移，不保证服务永久可用。GitHub 托管运行器仍需访问官方 Actions、Ubuntu 软件源及 PyPI；pip 缓存仅用于提速，失效时会重新下载。

## 许可与致谢

- [简历文档类](resume.cls)：[LPPL 1.3c](https://www.latex-project.org/lppl.txt)，源自 [YAAC](https://github.com/darwiin/yaac-another-awesome-cv)。
- [Font Awesome 映射生成器](fontawesome5/make-fontawesome5.py)：MIT。碰撞图像数据见 [HE7086 的 MIT 许可](md5-hashquine/LICENSE)。
- 简历内容：[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，作者 [de-conf](https://github.com/de-conf/resume)。
