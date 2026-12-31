-- Shade each repeated question, so that it stands apart from its solution.
function Div(div)
  if div.classes:includes("question") then
    local out = pandoc.List({ pandoc.RawBlock("typst", '#block(fill: rgb("#fdf3d7"), inset: 9pt, radius: 4pt, width: 100%, breakable: false)[') })
    out:extend(div.content)
    out:insert(pandoc.RawBlock("typst", "]"))
    return out
  end
end

function Header(h)
  if h.level == 1 then return { pandoc.RawBlock("typst", "#pagebreak(weak: true)"), h } end
end
