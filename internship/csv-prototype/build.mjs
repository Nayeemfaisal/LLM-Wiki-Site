import {build} from 'esbuild';
await build({entryPoints:['src/main.tsx'],bundle:true,minify:true,outfile:'app.js',format:'esm',jsx:'automatic',define:{'process.env.NODE_ENV':'"production"'},legalComments:'linked'});
console.log('Built app.js and app.css for static hosting.');
