# 中文简历模板 · XeLaTeX

[查看个人简历](resume-zh.pdf) · [模板示例](main.tex) · [页眉与页脚](page-style.tex) · [构建流程](.github/workflows/ci.yml)

写自己的简历，从 **`main.tex`** 开始。它使用虚构示例、A4 单栏布局和 TeX Live 自带字体，不需要照片、Python 或 MD5 处理。`resume-zh.tex` 是仓库作者的个人版，使用独立的发布流程。

## 上传到 Overleaf

1. 新建空项目，只上传 [main.tex](main.tex)、[resume.cls](resume.cls) 和 [page-style.tex](page-style.tex)，放在同一目录。也可以直接导入下方生成的 ZIP。
2. 主文件设为 `main.tex`，编译器选 **XeLaTeX**，使用较新的完整 TeX Live。
3. 修改 `\name{名}{姓}`、`\tagline`、`\keywords`、`\profile` 和各节正文。记得一并替换页脚邮箱。要显示头像，上传 `photo.jpg` 并取消 `\photo` 那一行的注释。

不要把整个仓库当作模板上传：根目录包含个人资料、本地版 `fontawesome5.sty` 和个人版编译配置。

## 本地生成模板

在仓库根目录运行 `make template`。Ubuntu 上可以这样安装依赖并构建：

```bash
sudo apt-get install make zip latexmk texlive-xetex texlive-lang-chinese \
  texlive-latex-extra texlive-fonts-extra texlive-plain-generic
make template
```

| 输出 | 用途 |
| --- | --- |
| `dist/template/main.pdf` | 模板预览 |
| `dist/resume-template.zip` | 只包含上述三个源文件，可直接上传 |

解压后运行 `latexmk -xelatex main.tex` 即可独立编译。直接使用 `xelatex` 时至少编译两遍，使总页数和末页备注生效。请修改根目录源文件，`dist/template/` 中的副本会在下次构建时更新。自行添加的照片需要另外上传。

## 定制页眉页脚

在主文件的 `\input{page-style}` 之后、`\begin{document}` 之前设置。示例已定义的项目直接修改原行即可。

```tex
\renewcommand*{\firstPageTitle}{个人简历}
\renewcommand*{\runningTitle}{\resumeName}
\renewcommand*{\headerRight}{\resumeTagline}
\renewcommand*{\footerLeft}{\resumeName\quad\texttt{hello@example.com}}
\renewcommand*{\footerRight}{\thepage{} / \PreviousTotalPages}
\renewcommand*{\lastPageNote}{更新日期：\today}
```

首页左侧用 `\firstPageTitle`，续页改用 `\runningTitle`。右侧和页脚两端通用于所有页面。将某项设为 `{}` 即可隐藏；末页备注默认关闭。字号、颜色、分隔线和对齐方式集中在 `page-style.tex`。首页的头像和联系方式属于正文资料区，用 `\photo` 和 `\profile` 设置。

用 `\documentclass[zh,portable,monochrome]{resume}` 可切换为黑白主题。正文示例展示了 `\sectionTitle`、`entries`、`competences` 和 `educations` 的用法。

## 个人版与自动发布

个人版另需 IBM Plex Serif、IBM Plex Mono、Font Awesome 5 Free 和 Brands、Fontconfig、Python 3.13 及 pip。中文优先使用思源宋体 SC，未安装时使用 Noto Serif CJK SC。CI 从 Ubuntu 安装 `fonts-ibm-plex` 和 `fonts-noto-cjk`，从 TeX Live 注册 Font Awesome 5，不再从个人仓库下载字体。不同字体版本可能造成换行差异。

```bash
make zh
python3 md5-hashquine/build.py --check resume-zh.pdf
md5sum resume-zh.pdf
```

首次构建需联网安装 Python 依赖，安装目录为 `md5-hashquine/.cache/`。[HE7086 的预计算模板](https://github.com/HE7086/pdf-md5-hashquine/releases/tag/optimized) 已随仓库保存在 `md5-hashquine/optimized.pdf`，构建时校验 SHA-256，不请求上游发布页。`make zh` 通过 `.latexmkrc` 在 XeLaTeX 编译后处理末页，不能用单次 `xelatex` 代替。请保留个人版 `\lastPageNote` 中的 `/ResumeHash MP` 标记。末页 MD5 是自引用演示，不是数字签名，不能证明文件来源或防止恶意篡改。

Push 和 Pull Request 都会检查代码、构建模板和个人版并测试 PDF。只有推送到 `master` 且个人版输入发生变化时，发布任务才会将通过测试的 `resume-zh.pdf` 提交回仓库。仅修改 `main.tex` 不会发布个人版。只需模板时可直接使用 ZIP，无需启用工作流。

### 为什么有两次 checkout？

`actions/checkout@…` 中 `@` 后面的 SHA 固定的是 **GitHub 官方工具的代码版本**，其对应的版本号写在行尾。它不会把简历锁定到某次历史提交。工作流默认检出本次推送的提交或 PR 的合并结果。

- **构建与验证**：只读。仅在 `master` 推送时拉取完整历史（`fetch-depth: 0`），用来查找机器人上次发布的版本；其他情况只取当前版本。
- **发布个人简历**：另一台运行器没有上一步的工作目录，因此再次检出。只有这一步所在的任务拥有写权限，且只下载本次测试通过的 PDF，不重新执行构建脚本。

固定 SHA 防止版本漂移，不保证服务永久可用。GitHub 托管运行器仍需访问官方 Actions、Ubuntu 软件源及 PyPI；pip 缓存仅用于提速，失效时会重新下载。

## 许可与致谢

- [简历文档类](resume.cls)：[LPPL 1.3c](https://www.latex-project.org/lppl.txt)，源自 [YAAC](https://github.com/darwiin/yaac-another-awesome-cv)。
- [Font Awesome 映射生成器](fontawesome5/make-fontawesome5.py)：MIT。碰撞图像数据见 [HE7086 的 MIT 许可](md5-hashquine/LICENSE)。
- 示例及简历内容：[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，作者 [de-conf](https://github.com/de-conf/resume)。
