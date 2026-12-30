import { readFileSync } from "node:fs"

export default function () {
  const records = JSON.parse(readFileSync("stories.json", "utf8"))
  const posts = records.filter(row => row.published).reverse()
  const links = posts.map(({ slug, title }) => ({ slug, title }))
  return [
    { output: "index.html", title: "Latest stories", items: links.slice(0, 5) },
    { output: "posts/index.html", title: "All posts", items: links },
    ...posts.map(post => ({
      output: "posts/" + post.slug + "/index.html",
      title: post.title,
      post,
      paragraphs: post.body.split("\n").filter(line => line.trim()),
    })),
  ]
}
