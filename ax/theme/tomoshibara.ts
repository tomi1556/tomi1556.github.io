// 灯原テーマ：夜の紺と灯りの琥珀。角はドット絵に合わせて四角。
import {defineTheme} from '@astryxdesign/core/theme';
import {neutralTheme} from '@astryxdesign/theme-neutral';

export const colorModes = ['dark'];

const amber = '#F2B544';
const paper = '#E9EEF6';
const mu = '#BFC9DB';

export const tomoshibaraTheme = defineTheme({
  name: 'tomoshibara',
  extends: neutralTheme,
  radius: {base: 0, multiplier: 0},
  typography: {
    body: {family: 'Zen Kaku Gothic New', fallbacks: 'sans-serif'},
    heading: {family: 'Dela Gothic One', fallbacks: 'sans-serif'},
    code: {family: 'DotGothic16', fallbacks: 'monospace'},
  },
  // 灯原のボタン：下に影のある押しボタン（サイトの .pbtn / .gbtn と同じ形）
  components: {
    button: {
      base: {fontWeight: '700'},
      'variant:primary': {boxShadow: 'inset 0 -4px 0 #B47A1E, inset 0 2px 0 #FFD98A'},
      'variant:secondary': {borderWidth: '2px', borderStyle: 'solid', borderColor: 'rgba(233,238,246,.38)', backgroundColor: 'rgba(10,18,38,.35)'},
    },
    toast: {
      base: {backgroundColor: '#16285A', color: '#E9EEF6', borderWidth: '2px', borderStyle: 'solid', borderColor: '#F2B544'},
    },
  },
  tokens: {
    '--color-accent': amber,
    '--color-accent-muted': 'rgba(242,181,68,.16)',
    '--color-on-accent': '#24180A',
    '--color-text-accent': amber,
    '--color-icon-accent': amber,
    '--color-background-body': '#0A1226',
    '--color-background-surface': '#111C38',
    '--color-background-card': '#122046',
    '--color-background-popover': '#16285A',
    '--color-background-muted': '#0E1730',
    '--color-text-primary': paper,
    '--color-text-secondary': mu,
    '--color-text-disabled': '#6B7795',
    '--color-icon-primary': paper,
    '--color-icon-secondary': mu,
    '--color-icon-disabled': '#6B7795',
    '--color-border': 'rgba(233,238,246,.16)',
    '--color-border-control': 'rgba(233,238,246,.38)',
    '--color-border-emphasized': 'rgba(233,238,246,.6)',
    '--color-error': '#E0453A',
    '--color-text-error': '#FF7A6E',
    '--color-success': '#86C96F',
    '--color-text-success': '#86C96F',
    '--color-info': '#5AAAFF',
    '--color-text-info': '#5AAAFF',
    '--color-warning': amber,
    '--color-text-warning': amber,
    '--color-overlay': 'rgba(3,5,11,.72)',
    '--color-tint-hover': 'rgba(242,181,68,.10)',
    '--color-overlay-hover': 'rgba(255,255,255,.06)',
    '--color-overlay-pressed': 'rgba(255,255,255,.12)',
    '--color-skeleton': 'rgba(233,238,246,.08)',
  },
});
export default tomoshibaraTheme;
