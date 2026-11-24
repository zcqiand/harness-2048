// 广告位预留：棋盘组件下方一条横幅占位区，组件空挂，不接任何广告代码。
// 落位形态照正文 7.4 / 清单7-9：位置先锁住，接通那天只改占位组件内部（接通留给创业落地篇，ch18 埋点）。
export function AdBanner() {
  return <div data-testid="ad-banner" className="h-16 w-full"></div>;
}
