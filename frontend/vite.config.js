import {defineConfig} from 'vite';

const target = process.env.TPMS_BACKEND || 'http://127.0.0.1:8001';
const proxy = {'/api': {target}, '/admin': {target}, '/static': {target}, '/media': {target}, '/visas/files': {target}};
export default defineConfig({server: {proxy, host: "127.0.0.1", port: 5174, strictPort: true}, preview: {proxy}});
