export default { esbuild: { jsx: "automatic" }, build: { outDir: "../static", emptyOutDir: true },
  server: { proxy: { "/api": "http://127.0.0.1:8000" } } };
