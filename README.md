# SalesPulse · Phase 12

Run the simulator, FastAPI, Kafka, Python worker, PostgreSQL and Streamlit from one PowerShell window. This lab uses a single Kafka broker. Only the API and dashboard are exposed, both on your computer.

## First start on Windows

1. Stop the old simulator with Ctrl+C. Wait for your old worker to catch up before stopping it. Stop the old FastAPI and Streamlit processes to free ports 8000 and 8501. Leave Docker Desktop and the Phase 10 PostgreSQL container running.
2. Extract this ZIP separately. In VS Code, open the folder containing **prepare.py** and **compose.yaml**. Open a terminal there. No virtual environment is needed.
3. Run the following commands one at a time.

```powershell
python prepare.py
docker compose config --quiet
docker compose up --build -d --wait
docker compose ps
```

The first command reads the running Phase 10 database using Docker and PostgreSQL's COPY command. Check the printed row count and revenue against your old dashboard. Only sales already saved are copied. The new Kafka broker begins with an empty log. To practice from scratch instead, run `python prepare.py --empty` in place of the first command on initial setup.

The script creates a local password in .env and a sales snapshot in seed/sales.csv. Keep both private and alongside this project. Both are excluded from the image build and Git. Running prepare.py again leaves the snapshot alone. The new database imports it only when initializing its own volume. The old and new databases are independent from then on.

**Success** · Six services should appear. Visit [SalesPulse](http://127.0.0.1:8501) and [FastAPI docs](http://127.0.0.1:8000/docs). The simulator sends an order roughly every two seconds. The new dashboard can already show more rows than the snapshot.

## Understand the Dockerfile

Read **Dockerfile** top to bottom. FROM provides Python 3.12. WORKDIR sets the folder inside each container. Installing the requirements before copying app code lets Docker reuse the dependency layer after a code change. USER runs Python as a regular user. Compose picks a different command for each Python service using the same build instructions.

## Understand the network

| Caller | Address | Meaning |
| --- | --- | --- |
| Simulator | http://api:8000/orders | Sends an order to FastAPI |
| API and worker | kafka:9092 | Publish and consume sales.orders |
| Worker and dashboard | postgres:5432 | Write and read sales |
| Windows browser | http://127.0.0.1:8501 | Open the dashboard |

Inside a container, 127.0.0.1 points back to that container. Compose gives each service a network name. In **compose.yaml**, follow the API_URL and KAFKA_BROKER settings into app/simulator.py and app/orders.py. Health checks tell Compose when dependencies are ready. Named volumes preserve the broker log and database between runs.

## Experiment 1 · Confirm duplicate protection

```powershell
docker compose stop simulator
docker compose exec worker python check.py
docker compose logs --tail 20 worker
docker compose start simulator
```

This deliberately sends two messages with one fresh test ID. Look for Saved then Duplicate for the same ID. Expect one new Delhi sale worth ₹3,000. The primary key protects the total even when Kafka delivers the order again. Each run adds one new test sale.

## Experiment 2 · Share three partitions

```powershell
docker compose up -d --scale worker=3
docker compose exec kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server kafka:9092 --describe --group sales-postgres-v1 --members --verbose
```

Give the group a few seconds to rebalance. The new broker creates sales.orders with three partitions by default. Look for one partition per worker. Return to one worker with `docker compose up -d --scale worker=1`.

## Daily commands

- Start or rebuild the project with `docker compose up --build -d`.
- Follow events with `docker compose logs -f simulator api worker`. Ctrl+C exits the log view.
- Query the new database with `docker compose exec postgres psql -U salespulse -d salespulse -c "SELECT COUNT(*), SUM(total_inr) FROM sales;"`.
- Stop this project with `docker compose down`. Keep the volumes to retain the new sales. Avoid the -v flag.
- If the simulator reports connection errors, run `docker compose ps -a` and `docker compose logs --tail 60 api kafka`. If PostgreSQL fails during initialization, inspect `docker compose logs postgres` before changing anything.
- If the old database is unavailable, open the original project folder and run `python setup_pg.py` using its virtual environment. Then return here to prepare the snapshot.
- If only one of .env and seed/sales.csv is present, restore the missing file from your local backup. The password in .env must continue to match the initialized database.

This build is for local learning. Run only simulated orders. Production deployment requires separate decisions on authentication, secrets, transport security, replication and operational monitoring.
