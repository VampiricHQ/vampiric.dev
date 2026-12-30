import React from "react"

export function Head({ pageContext }) {
  return <><title>{pageContext.title} · field_notes</title><link rel="stylesheet" href="/assets/vamp.css" /></>
}

export default function Publication({ pageContext: { title, items, post } }) {
  return <>
    <nav><a className="link font-semibold" href="/">field_notes</a><a className="link" href="/posts/">All posts</a></nav>
    <main>
      {post ? <article>
        <a href="/posts/">← All posts</a>
        <h1>{title}</h1>
        {post.cover && <img src={"/media/" + post.cover + ".png"} alt={post.alt} />}
        {post.body.split("\n").filter(line => line.trim()).map((line, index) => <p key={index}>{line}</p>)}
      </article> : <>
        <small>field_notes</small><h1>{title}</h1>
        <ul>{items.map(item => <li key={item.slug}><a href={"/posts/" + item.slug + "/"}>{item.title}</a></li>)}</ul>
      </>}
    </main>
    <footer>Built with Gatsby</footer>
  </>
}
