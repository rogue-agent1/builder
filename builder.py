#!/usr/bin/env python3
"""builder: Builder pattern for complex object construction."""
import sys

class Builder:
    def __init__(self):
        self._data = {}
    def set(self, key, value):
        self._data[key] = value; return self
    def build(self):
        return dict(self._data)

class QueryBuilder:
    def __init__(self, table):
        self._table = table; self._wheres = []; self._order = None
        self._limit = None; self._offset = None; self._cols = ["*"]
        self._joins = []
    def select(self, *cols):
        self._cols = list(cols); return self
    def where(self, condition):
        self._wheres.append(condition); return self
    def order_by(self, col, desc=False):
        self._order = f"{col} DESC" if desc else col; return self
    def limit(self, n):
        self._limit = n; return self
    def offset(self, n):
        self._offset = n; return self
    def join(self, table, on):
        self._joins.append(f"JOIN {table} ON {on}"); return self
    def build(self):
        sql = f"SELECT {', '.join(self._cols)} FROM {self._table}"
        for j in self._joins: sql += f" {j}"
        if self._wheres: sql += " WHERE " + " AND ".join(self._wheres)
        if self._order: sql += f" ORDER BY {self._order}"
        if self._limit is not None: sql += f" LIMIT {self._limit}"
        if self._offset is not None: sql += f" OFFSET {self._offset}"
        return sql

class HTMLBuilder:
    def __init__(self, tag):
        self._tag = tag; self._attrs = {}; self._children = []; self._text = ""
    def attr(self, key, value):
        self._attrs[key] = value; return self
    def text(self, t):
        self._text = t; return self
    def child(self, builder):
        self._children.append(builder); return self
    def build(self):
        attrs = "".join(f' {k}="{v}"' for k, v in self._attrs.items())
        inner = self._text + "".join(c.build() for c in self._children)
        return f"<{self._tag}{attrs}>{inner}</{self._tag}>"

def test():
    # Generic builder
    obj = Builder().set("name", "Alice").set("age", 30).build()
    assert obj == {"name": "Alice", "age": 30}
    # Query builder
    sql = (QueryBuilder("users")
           .select("id", "name")
           .where("age > 18")
           .where("active = 1")
           .order_by("name")
           .limit(10)
           .build())
    assert "SELECT id, name FROM users" in sql
    assert "WHERE age > 18 AND active = 1" in sql
    assert "ORDER BY name" in sql
    assert "LIMIT 10" in sql
    # Join
    sql2 = (QueryBuilder("orders")
            .join("users", "orders.user_id = users.id")
            .where("orders.total > 100")
            .build())
    assert "JOIN users ON" in sql2
    # HTML builder
    html = (HTMLBuilder("div")
            .attr("class", "container")
            .child(HTMLBuilder("h1").text("Title"))
            .child(HTMLBuilder("p").text("Hello"))
            .build())
    assert '<div class="container">' in html
    assert "<h1>Title</h1>" in html
    assert "<p>Hello</p>" in html
    print("All tests passed!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test": test()
    else: print("Usage: builder.py test")
