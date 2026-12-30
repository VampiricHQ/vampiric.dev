export default function (eleventyConfig) {
  eleventyConfig.addPassthroughCopy({ public: "/" })
  return { dir: { input: "src", output: "dist" } }
}
