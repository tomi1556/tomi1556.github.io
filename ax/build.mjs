// 技の組み立ての部品と CSS を assets/ax/ に書き出す。
import {build} from 'esbuild';
import {readFileSync, writeFileSync, mkdirSync} from 'node:fs';

const out = '../assets/ax';
mkdirSync(out, {recursive: true});

await build({
  entryPoints: ['src/build-island.jsx'],
  bundle: true,
  minify: true,
  format: 'esm',
  target: 'es2022',
  jsx: 'automatic',
  define: {'process.env.NODE_ENV': '"production"'},
  outfile: out + '/build-island.js',
  legalComments: 'linked',
  logLevel: 'info',
});

// Astryx の部品の CSS ＋ 灯原テーマ。リセットは入れない（サイトの CSS を崩さないため）。
// テーマの「reset」層は外す：Theme が <html> に付くので、残すとサイト全体の p・h1 などの字が変わってしまう。
const theme = readFileSync('theme/tomoshibara.css', 'utf8').replace(/@layer reset \{[\s\S]*?\n\}\n\}\n/, '');
if (theme.includes('@layer reset {')) throw new Error('reset layer not removed');
const css = readFileSync('node_modules/@astryxdesign/core/dist/astryx.css', 'utf8') + '\n' + theme;
writeFileSync(out + '/astryx.css', css);
console.log('wrote ' + out + '/astryx.css (' + Math.round(css.length / 1024) + ' KB)');
