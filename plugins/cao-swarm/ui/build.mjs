import { mkdir, readFile, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { build } from "esbuild";

const local = (path) => new URL(path, import.meta.url);
const bundle = await build({
  entryPoints: [fileURLToPath(local("./src/panel.ts"))],
  bundle: true,
  minify: true,
  write: false,
  format: "iife",
  target: "es2022",
});
const template = await readFile(local("./src/panel.html"), "utf8");
await mkdir(local("./dist/"), { recursive: true });
await writeFile(
  local("./dist/panel.html"),
  template.replace("<!--APP_SCRIPT-->", () => "<script>\n" + bundle.outputFiles[0].text + "\n</script>"),
);
