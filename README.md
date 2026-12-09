# Práctica Docker y Servicios — Redes IA

```
├── docker-compose.yml          # node-local + nginx en la red red-local
├── docker-compose.fase1.yml    # fase 1: app en el puerto 8080
├── Local/                      # app en Docker (Dockerfile + .dockerignore)
├── Remote/                     # app desplegada en alwaysdata
└── nginx/
    ├── default.conf            # proxy
    └── html/home/index.html    # página de inicio
```

## Uso

```bash
# Fase 1: http://localhost:8080
docker compose -f docker-compose.yml -f docker-compose.fase1.yml up -d node-local

# Versión final: http://localhost/home/
docker compose down
docker compose up -d --build
```

| URL                        | Destino                    |
|----------------------------|----------------------------|
| http://localhost/home/     | página con los tres botones |
| http://localhost/local/    | contenedor node-local      |
| http://localhost/remote/   | pruebaredes.alwaysdata.net |
| http://localhost/balanced/ | alterna entre los dos      |
