[English](README.md) | 中文

# City Car Driving 2 简体中文与西班牙语翻译

本仓库提供为《City Car Driving 2》添加简体中文与西班牙语的民间翻译补丁。每个补丁均为单个 `.pak` 文件,仅向游戏注册一个额外的语言选项,不修改、不覆盖游戏原有的任何文件,删除该文件即可恢复原状。

每种语言另附一个在浏览器中运行的小型编辑器,无需任何构建工具即可修订或改进译文。

补丁基于《City Car Driving 2》Build 126(revision 222730)制作。游戏大版本更新后,补丁可能需要重新生成,相关脚本见 [tools](tools/) 目录。

## 安装

1. 从[最新发行版(latest release)](https://github.com/sayluca/ccd2-translation-patch/releases/latest)下载你需要语言的 `.pak`:
   - 简体中文:`pakchunk999-Windows_P.pak`
   - 西班牙语:`pakchunk999es-Windows_P.pak`
2. 将该 `.pak` 复制到游戏的 `Paks` 目录:
   `…\City Car Driving 2.0\CityCarDriving2\Content\Paks\`
   在 Steam 中,可通过游戏右键菜单的「管理 → 浏览本地文件」打开该目录。
3. 启动游戏,在「设置 → 语言」中选择对应语言。

卸载方式:删除 `Paks` 目录中的该 `.pak` 文件。

一次只应安装一个语言包。每个语言包各自向游戏注册自身语言;若同时存在两个,游戏只会启用其中之一。

## 修改译文

译文可在浏览器中修改,无需安装任何程序。先从[最新发行版](https://github.com/sayluca/ccd2-translation-patch/releases/latest)下载项目 zip(或用 Code → Download ZIP)并解压,然后:

1. 打开语言文件夹中的编辑器(`zh-Hans/翻译编辑器.html` 或 `es/editor_traduccion.html`)。
2. 打开其同目录下的 `.csv` 文件(`翻译表.csv` 或 `traduccion.csv`)。
3. 左侧为英文原文(仅供参考),右侧为译文,只需修改右侧。条目可按分类筛选与搜索;当 `{变量}` 或复数结构与原文不一致时,该行会被标记。
4. 点击「生成补丁 .pak」,浏览器将保存一个用于覆盖的 `.pak`。
5. 将该 `.pak` 放入游戏 `Paks` 目录并重启。覆盖包优先于基础包生效,删除即可还原。

请勿使用 Excel 或 WPS 保存该 `.csv`(会破坏编码),请使用随附的编辑器。基础包需保持安装,它提供字体与语言选项;覆盖包仅替换文本。

编辑器界面提供英文、中文、西班牙语三种,可在页面顶部切换。若其中没有你的语言,选择英文即可,再配合浏览器自带的网页翻译就能上手。

## 添加其它语言

同样的流程可用于添加新的语言。对于拉丁字母语言,游戏自带字体通常已足够,主要工作是翻译文本、生成该语言专属的 pak 常量、改写编辑器,以及打包一个体积很小的基础 `.pak`。完整流程见 [`tools/维护说明.md`](tools/维护说明.md)。

## 许可与致谢

本仓库的工具与打包内容以 MIT 许可发布(见 [LICENSE](LICENSE))。中文补丁所附带的思源黑体子集依据 SIL Open Font License 1.1 分发(见 `zh-Hans/字体许可-SourceHanSans-OFL.txt`)。译文按现状提供,可自由使用与修改。

本项目为非官方民间制作,与游戏官方及开发商无关。游戏原文与商标归各自权利人所有。
