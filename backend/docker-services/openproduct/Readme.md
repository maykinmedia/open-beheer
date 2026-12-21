# Open Product

The `docker-compose.yml` compose file is available to run an instance of Open Product.

## docker compose

Start an instance in your local environment from this directory:

```bash
docker compose up
```

This brings up the admin at http://localhost:8005/admin/. You can log in with the `admin` / `admin`
credentials.

## Load fixtures

The fixtures in `./fixtures` are automatically loaded when the Open Product container starts.

To update a fixture run:

```shell
docker exec -it openproduct-openproduct-web-1 \
    python src/manage.py dumpdata \
    authtoken.token \
    producttypen \
    --natural-foreign \
    --natural-primary \
    --indent 4 \
    -o ./fixtures/data.json
```