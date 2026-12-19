# 名畫 SVG 重繪

The Muse, painting in SVG — famous paintings redrawn as paths, not pixels.

照一套三檔方法，把名畫重繪成靜態 SVG：先在原畫上疊格線量座標，再一檔一檔往上疊。畫廊在這裡：https://muse-artifact.github.io/svg-painting/

## 三檔

- **一檔 構圖骨架**：位置、大小、色塊，先把每個形狀站穩。
- **二檔 質感細節**：光暈、內部線條與明暗層次，畫面開始有空氣。
- **三檔 規則筆觸**：產生器以數千筆短劃重現筆法方向與密度，輸出靜態 SVG。

## 內容

- `painting-to-svg-method.md`：重繪指引，版號見 git tag（Pride Versioning）。
- `painting-to-svg-method-version-notes.md`：版本差異、待寫入、畫廊設展指引。
- `paintings/<slug>/`：每幅三檔 SVG 與產生器。PNG 與原圖不入版控，由 SVG 渲染或自 Wikimedia Commons 重抓。
- `gallery` orphan branch：畫廊里程碑快照，與主線無共同祖先。

## 授權

- 指引、version notes、產生器、程式碼與未來的 skill：MIT License，見 `LICENSE-MIT`。
- SVG 作品：CC BY 4.0，見 `LICENSE-CC-BY-4.0`。標示方式：muse-artifact/svg-painting（https://github.com/muse-artifact/svg-painting）。
- 原畫皆為公有領域，圖檔取自 Wikimedia Commons；重繪作品為新創作。
