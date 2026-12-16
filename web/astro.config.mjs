// @ts-check
import { defineConfig } from "astro/config";
import react from "@astrojs/react";
import tailwindcss from "@tailwindcss/vite";

// Fully static: `npm run build` writes web/dist, which is what gets published
// to skills.kalarislabs.com (public/CNAME is copied into it).
export default defineConfig({
  site: "https://skills.kalarislabs.com",
  output: "static",
  build: { format: "file" },
  integrations: [react()],
  vite: { plugins: [tailwindcss()] },
});
