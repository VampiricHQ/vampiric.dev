const fs = require("node:fs")
const path = require("node:path")

// Read only local files. Give Gatsby article data directly via pageContext
// so neither GraphQL nor a remote content service is required.
exports.createPages = async ({ actions }) => {
  const component = path.resolve("./src/templates/publication.jsx")
  const records = JSON.parse(fs.readFileSync("stories.json", "utf8"))
  const posts = records.filter(row => row.published).reverse()
  const links = posts.map(({ slug, title }) => ({ slug, title }))
  for (const [url, title, items] of [
    ["/", "Latest stories", links.slice(0, 5)],
    ["/posts/", "All posts", links],
  ]) {
    actions.createPage({ path: url, component, context: { title, items } })
  }
  for (const post of posts) {
    actions.createPage({ path: "/posts/" + post.slug + "/", component, context: { title: post.title, post } })
  }
}
