# LiquidVapor example server

A small Vapor 4 server that renders Liquid templates with `LiquidVapor`. It depends on the adapter in this repository by path. Run it from this directory, because it reads [`Templates/`](Templates) once at startup.

```sh
swift run LiquidVaporExample          # 127.0.0.1:8080; set LIQUIDVAPOR_PORT to change the port
curl localhost:8080/products
```

| Route | What it shows |
|---|---|
| `GET /health` | Liveness |
| `GET /products` | A page with a layout (`include`), a partial per product (`render`) and explicit `escape` |

Liquid does not escape output automatically. The second product's name is HTML; the template escapes it with `| escape`.
