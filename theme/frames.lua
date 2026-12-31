-- Turns each `::: frame` block into a numbered question and answer.
-- Inside the block, a horizontal rule (---) separates the two.
-- Add .calculus or .computing to mark the optional ones.
-- Give a frame a name, as in `::: {.frame #binomial}`, to link to it from another page.
-- Turns each `::: exercise` block into a numbered exercise.

local n = 0

local function chapter()
  local file = quarto.doc.input_file:match("([^/\\]+)$") or ""
  local digits = file:match("^(%d+)%-")
  return digits and tostring(tonumber(digits)) or nil
end

-- Keep lists of data such as (3 5 4 8 5) on one line.
local minus = "\u{2212}"
local function number(s)
  s = s:gsub(minus, "-")
  return s:match("^%-?[%d%.]+$") ~= nil
end
local function keep_lists(inlines)
  local out, i = pandoc.List(), 1
  while i <= #inlines do
    local el, last = inlines[i], nil
    if el.t == "Str" and el.text:sub(1, 1) == "(" and number(el.text:sub(2)) then
      local j = i + 1
      while inlines[j] and inlines[j].t == "Space" and inlines[j + 1] and inlines[j + 1].t == "Str" do
        local s = inlines[j + 1].text
        if number(s) then
          j = j + 2
        else
          local head = s:match("^(.-)%)")
          if head and number(head) then last = j + 1 end
          break
        end
      end
    end
    if last and last - i <= 16 then
      out:insert(pandoc.Span(pandoc.List({ table.unpack(inlines, i, last) }), { class = "data" }))
      i = last + 1
    else
      out:insert(el)
      i = i + 1
    end
  end
  return out
end

local function frame(div)
  local q, a, seen = pandoc.List(), pandoc.List(), false
  for _, b in ipairs(div.content) do
    if b.t == "HorizontalRule" and not seen then
      seen = true
    elseif seen then
      a:insert(b)
    else
      q:insert(b)
    end
  end
  if not seen then
    error("A frame has no --- between its question and its answer: "
      .. pandoc.utils.stringify(div):sub(1, 80))
  end
  n = n + 1
  local ch = chapter()
  local id = ch and (ch .. "." .. n) or tostring(n)
  local mark = ""
  if div.classes:includes("calculus") then mark = " ∫" end
  if div.classes:includes("computing") then mark = " R" end
  local label = pandoc.List({ pandoc.Link(id .. mark, "#q-" .. id:gsub("%.", "-")) })
  if div.identifier ~= "" then label:insert(1, pandoc.Span({}, { id = div.identifier })) end
  div.identifier = "q-" .. id:gsub("%.", "-")
  div.content = {
    pandoc.Div(pandoc.Plain(label), { class = "num" }),
    pandoc.Div(q, { class = "question" }),
    pandoc.Div(a, { class = "answer" }),
  }
  return div
end

local m = 0
local function exercise(div)
  m = m + 1
  local ch = chapter()
  local id = ch and (ch .. "." .. m) or tostring(m)
  local mark = ""
  if div.classes:includes("calculus") then mark = " ∫" end
  if div.classes:includes("computing") then mark = " R" end
  div.identifier = "ex-" .. id:gsub("%.", "-")
  div.content:insert(1, pandoc.Div(
    pandoc.Plain({ pandoc.Link("Exercise " .. id .. mark, "#" .. div.identifier) }), { class = "num" }))
  return div
end

local function law(div)
  local title = div.attributes.title or ""
  div.attributes.title = nil
  div.content:insert(1, pandoc.Para({ pandoc.Strong(title) }))
  return div
end

return {
  { Inlines = keep_lists },
  {
    traverse = "topdown",
    Div = function(div)
      if div.classes:includes("frame") then return frame(div), false end
      if div.classes:includes("exercise") then return exercise(div), false end
      if div.classes:includes("law") then return law(div), false end
    end,
  },
}
