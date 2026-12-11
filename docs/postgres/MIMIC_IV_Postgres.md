# Full MIMIC-IV on your laptop — Week 7

**Who this is for.** Each of your for your own laptop. There is no shared lab server. Working as a group does not change this: each person installs PostgreSQL, downloads the credentialed extract, loads it, and runs the Week 7 Python. Work together and compare error messages. 

**When to use it.** During the Week 7. The `chartevents` load may take several hours. Plan on the laptop staying awake after class. This file is the reference for that.

**What “done” looks like on your machine.** `python scripts/week7_load_postgres.py` prints a CardioGuard count and an adult ICU count from `localhost`. The picture of the database is `docs/figures/11_postgres_mimic_iv.png`. The notebook is `notebooks/week7_one_postgres.ipynb`.

This repository does not contain MIMIC-IV, a password, or a filled-in row count. Those exist only on the laptop that loaded them.

---

## 1. One database, two projects, your laptop

| What | Where it lives on your laptop | In the public GitHub repo? |
|---|---|---|
| PostgreSQL 16, database `mimiciv`, user `mimic` | `localhost` port `5432` | No |
| Full MIMIC-IV (not the demo) | schemas `mimiciv_hosp` and `mimiciv_icu` | No. The CSV dump stays outside this repo. |
| UCI Cleveland means | `cdss.uci_moments` | No. `src/data/uci.py` computes them when you run the loader. |
| Synthetic CardioGuard | `cdss.patients` | No. `src/data/synthetic.py` generates them (seed 42). |
| Adult ICU stays | view `cdss.v_mimic_adult_icu` over the full extract | The view definition is in `src/data/postgres_store.py`. The rows are not. |
| Password | `.env` only | `.env.example` is committed with an empty password. |

Sepsis-SAGE reads the full extract. CardioGuard does not: MIMIC-IV is an ICU database and the wrong population for 10-year ASCVD. Both still use this one local database. `data.use_mimic_demo` is false. A missing extract is a failed command, not a switch to the demo.

```text
your laptop
└── PostgreSQL database mimiciv
    ├── mimiciv_hosp / mimiciv_icu     you load these from PhysioNet
    └── cdss                           Week 7 Python creates this after the load
        ├── uci_moments
        ├── patients                   synthetic CardioGuard
        └── v_mimic_adult_icu
```

---

## 2. Time and disk, per laptop

 Class time is not long enough for `chartevents`.

| Step | Sepsis-SAGE | CardioGuard and UCI | Plan on |
|---|---|---|---|
| Install PostgreSQL and create database `mimiciv` | Your laptop | Same database | 30–45 minutes |
| Download the credentialed MIMIC-IV files from PhysioNet | This is the sepsis source | Not used as rows | Often 1–3 hours, sometimes longer |
| MIT-LCP load (`build_mimic.sh` or the SQL files) | `chartevents` is the slow table | Waits on the same load | Many hours. Leave the laptop plugged in and awake. An interrupted load can resume. |
| Python venv, `.env`, architecture test | Shared project code | Shared project code | 20–30 minutes. You can do this while the download runs. |
| `python scripts/week7_load_postgres.py` | Creates the adult-ICU view and counts it | Writes about 450 CardioGuard rows and 4 UCI means, with the default YAML | A few minutes after MIMIC is loaded |
| Notebook in VS Code, counts into the progress report | Your `patients` and `icustays` | Your `cdss.patients` | 30–45 minutes |

**Before your start** , confirm the download size on the PhysioNet page for the version you were approved for to make sure you have enough room. The course file `config/config.yaml` names `mimic_iv_version`. Write the version you actually loaded in `docs/environment_notes.md`.

Week 7 does not build `mimiciv_derived` (concepts such as `sepsis3`). Turn concepts off in the command below so the laptop spends its time on the core tables. You can build concepts in a later week.

---

## 3. What you can finish before the MIMIC files arrive

The loader in section 6 needs the CSV dump. These steps do not:

1. Install PostgreSQL (section 4) and create the empty database (section 5).
2. Clone this repo, create `.venv`, `pip install -r requirements.txt`, copy `.env.example` to `.env`.
3. `python -m pytest tests/test_week7_architecture.py -q` (expects 4 passed).
4. Read `src/agents/architecture.py` and `docs/figures/12_week7_agent_message_flow.png`.
5. Draft the progress report sections that do not need your counts.

`python scripts/week7_load_postgres.py` **will fail** until `mimiciv_hosp.patients` exists. That failure is the correct guard. Do not turn the demo flag on to get past it.

---

## 4. Install PostgreSQL 16 on your laptop

Python connects to `127.0.0.1` with the password in `.env`. After install, `psql` must be on your PATH.

### macOS

Homebrew:

```bash
brew install postgresql@16
brew services start postgresql@16
```

Apple Silicon:

```bash
echo 'export PATH="/opt/homebrew/opt/postgresql@16/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

Intel Macs use `/usr/local/opt/postgresql@16/bin` instead of `/opt/homebrew/opt/postgresql@16/bin`.

```bash
psql --version
```

You want a line that includes `16`.

While the MIMIC load runs later, stop the laptop from sleeping:

```bash
caffeinate -dims
```

Leave that terminal open until `build_mimic.sh` finishes.

### Windows

1. Install **PostgreSQL 16** from the EDB installer at [postgresql.org/download/windows](https://www.postgresql.org/download/windows/). Remember the superuser password you type for the `postgres` role. Keep port **5432**. Install the command-line tools when the installer offers them.
2. Install **Git for Windows** if you do not already have it. You will use **Git Bash** to run the MIT-LCP shell script. PowerShell is still what you use for the Python venv.
3. Add `C:\Program Files\PostgreSQL\16\bin` to your user PATH (Settings → System → About → Advanced system settings → Environment Variables). Open a new terminal and run `psql --version`.
4. Set the power plan so the laptop **never sleeps** when plugged in. `chartevents` dies if the machine sleeps, and you will think the script is broken.

`.ps1` means a PowerShell script. You do not write one for Week 7. If Windows blocks the venv activator, run `.\.venv\Scripts\Activate.ps1` from PowerShell, or `.\.venv\Scripts\activate.bat` from Command Prompt.

### Linux

Ubuntu or Debian:

```bash
sudo apt update
sudo apt install -y postgresql postgresql-contrib
sudo service postgresql start
psql --version
```

Fedora:

```bash
sudo dnf install -y postgresql-server postgresql
sudo postgresql-setup --initdb
sudo systemctl enable --now postgresql
psql --version
```

Linux often lets the OS user `postgres` in through a local socket (“peer” authentication) and asks for a password only on `localhost`. The Week 7 Python uses `localhost` and a password. If section 8 says `password authentication failed` or `Peer authentication failed`, use section 11.

Stop suspend while the load runs (GNOME: Settings → Power → Automatic suspend off; or run the load under `systemd-inhibit --what=sleep`).

---

## 5. Create the role and the empty database

Pick a password you can type. It goes in `.env` and nowhere else.

### macOS (Homebrew)

```bash
createuser --pwprompt --login mimic
createdb -O mimic mimiciv
psql -h localhost -U mimic -d mimiciv -c "SELECT current_user, current_database();"
```

### Windows (SQL Shell or PowerShell)

Open **SQL Shell (psql)**. Press Enter for Server, Database, Port, and Username (`postgres`), then type the superuser password from the installer.

```sql
CREATE ROLE mimic LOGIN PASSWORD 'choose-a-password';
CREATE DATABASE mimiciv OWNER mimic;
\c mimiciv mimic
SELECT current_user, current_database();
```

`\c mimiciv mimic` connects to database `mimiciv` as user `mimic`. It will ask for the password you just set.

### Linux

```bash
sudo -u postgres psql -c "CREATE ROLE mimic LOGIN PASSWORD 'choose-a-password';"
sudo -u postgres psql -c "CREATE DATABASE mimiciv OWNER mimic;"
psql -h localhost -U mimic -d mimiciv -c "SELECT current_user, current_database();"
```

The last command must print `mimic` and `mimiciv`. If it never asks for a password and then says peer authentication failed, you omitted `-h localhost`.

---

## 6. Download full MIMIC-IV onto the laptop

You need a PhysioNet account, completed CITI training, and a signed MIMIC-IV Data Use Agreement. The demo (about 100 patients) does not satisfy Week 7.

Put the files **outside** this git repo. A safe folder:

| OS | Folder |
|---|---|
| macOS or Linux | `$HOME/physionet/mimiciv/2.2` |
| Windows | `C:\physionet\mimiciv\2.2` |

No spaces in the path. The folder must contain `hosp\` and `icu\` (or `hosp/` and `icu/`) full of `.csv` or `.csv.gz` files. Do not unpack them into `datasets/`.

Browser: sign in to PhysioNet, open the MIMIC-IV files for the version in `config/config.yaml`, and download. Record that version in `docs/environment_notes.md`.

macOS or Linux, from a terminal, if you would rather mirror the site (replace the username; it will ask for the PhysioNet password):

```bash
cd ~
wget -r -N -c -np --user YOUR_PHYSIONET_USERNAME --ask-password \
  https://physionet.org/files/mimiciv/2.2/
```

If PhysioNet only offers a newer version than 2.2, download that version and pass its folder to the loader. Do not rename a 3.x folder to 2.2.

Windows can use the same `wget` line inside Git Bash, or the browser. Either way, check that `hosp` and `icu` are direct children of the version folder.

---

## 7. Load MIMIC-IV into your local database

The loader is the MIT-LCP script, not code in this course repo:

[mimic-code / mimic-iv / buildmimic / postgres](https://github.com/MIT-LCP/mimic-code/tree/main/mimic-iv/buildmimic/postgres)

Clone it outside this project:

```bash
cd ~
git clone https://github.com/MIT-LCP/mimic-code.git
```

On Windows, run the following in **Git Bash**, not in PowerShell. Mac and Linux use the normal terminal.

```bash
export PGHOST=localhost
export PGPORT=5432
export PGDATABASE=mimiciv
export PGUSER=mimic
export PGPASSWORD='choose-a-password'
export MIMIC_MAKE_CONCEPTS=false

# Mac/Linux path. Windows Git Bash: /c/physionet/mimiciv/2.2
~/mimic-code/mimic-iv/buildmimic/postgres/build_mimic.sh ~/physionet/mimiciv/2.2
```

What that script does, in order: create `mimiciv_hosp` and `mimiciv_icu`, `COPY` each file, then add constraints and indexes. It records progress in `mimiciv_build_progress`. If the laptop sleeps or the script is stopped, run the same command again. Finished tables are skipped. `chartevents` is the one that looks stuck. A pause of hours on that table is the normal case described by MIT-LCP. `COPY 0` on a later line can also be normal for an empty partition.

Concepts stay off (`MIMIC_MAKE_CONCEPTS=false`). Week 7 does not need `mimiciv_derived`.

### Windows if Git Bash will not run the shell script

From `C:\mimic-code\mimic-iv\buildmimic\postgres`, in PowerShell, after `psql` is on the PATH:

```powershell
$env:PGPASSWORD = "choose-a-password"
psql -h localhost -U mimic -d mimiciv -f create.sql
psql -h localhost -U mimic -d mimiciv -v ON_ERROR_STOP=1 -v mimic_data_dir="C:/physionet/mimiciv/2.2" -f load_gz.sql
psql -h localhost -U mimic -d mimiciv -v ON_ERROR_STOP=1 -f constraint.sql
psql -h localhost -U mimic -d mimiciv -v ON_ERROR_STOP=1 -f index.sql
```

Use `load.sql` instead of `load_gz.sql` if you decompressed the files to `.csv`. Forward slashes in `mimic_data_dir` avoid escape problems.

---

## 8. Point this repo at your laptop

From the Week 7 repo root.

macOS or Linux:

```bash
python3.9 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Windows PowerShell:

```powershell
py -3.9 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env`. Host stays `localhost` even if a teammate already finished:

```bash
MIMIC_DB_HOST=localhost
MIMIC_DB_PORT=5432
MIMIC_DB_NAME=mimiciv
MIMIC_DB_USER=mimic
MIMIC_DB_PASSWORD=choose-a-password
```

`config/config.yaml` may name the host, port, database, user, and schemas. It must not contain the password. Environment variables override the YAML host settings.

In VS Code: **File → Open Folder** on this repo, **Python: Select Interpreter**, choose `.venv`, then open `notebooks/week7_one_postgres.ipynb`.

---

## 9. Load UCI means and synthetic CardioGuard into that same database

Run this only after section 7 has created `mimiciv_hosp.patients`. It does not download MIMIC. It does not read the demo.

```bash
python scripts/week7_postgres_inspect.py
python scripts/week7_load_postgres.py
```

You should see exact counts for `patients`, `admissions`, `diagnoses_icd`, `icustays`, and `d_items`, plus a planner estimate for `labevents` and `chartevents`. Then:

```text
[week7] uci moments stored: 4
[week7] CardioGuard rows in cdss.patients: 450
[week7] adult ICU stays in cdss.v_mimic_adult_icu: <your count>
[week7] sepsis source is full MIMIC-IV. CardioGuard is synthetic in the same database.
```

`450` and `4` come from `config/config.yaml` (`n_synthetic_patients: 900`, half of them CardioGuard) and from the four Cleveland means (age, sex, systolic pressure, cholesterol). The adult ICU count comes from your extract. Write it in `docs/environment_notes.md`. Do not invent it, and do not copy a teammate’s number unless you have queried your own database.

If UCI’s website blocks the download, the loader still stores the documented fallback means and continues. Say so in `environment_notes.md`.

Open the notebook and run all cells. Teal bars are full MIMIC-IV. Brown bars are `cdss`. Both came from `localhost`.

---

## 10. Check your laptop against the group without sharing the database

Each teammate’s `.env` says `MIMIC_DB_HOST=localhost`.

| Check | Should match across laptops that loaded the same MIMIC-IV version? |
|---|---|
| `mimiciv_hosp.patients` | Yes |
| `mimiciv_icu.icustays` | Yes |
| `cdss.v_mimic_adult_icu` | Yes |
| `cdss.patients` | Yes, 450 with the default seed and N |
| `cdss.uci_moments` | Yes, unless one person used the network and another used the fallback. Compare the four values. |

If a count is far smaller than the rest of the group, that laptop’s `COPY` did not finish. Re-run section 7. Do not import a `pg_dump` from a teammate. Each person needs to have run the load.

---

## 11. When a command fails

| What you see | What to do |
|---|---|
| `MIMIC_DB_PASSWORD is empty` | Fill `.env`. The YAML file is the wrong place. |
| `password authentication failed for user "mimic"` | The password in `.env` is not the role password. Recreate the role password in `psql` and edit `.env`. |
| `Peer authentication failed` | You connected through a local socket. Add `-h localhost` to `psql`, and set `PGHOST=localhost` before `build_mimic.sh`. |
| `Full MIMIC-IV is not in this database` | Section 7 is not finished. Do not set `use_mimic_demo: true`. |
| `relation "mimiciv_hosp.patients" does not exist` | `create.sql` did not run against database `mimiciv`, or you are connected to the wrong database. `SELECT current_database();` |
| The script sits on `COPY` for hours | That is `chartevents`. Confirm the process is still running and the laptop is not asleep. |
| `psql` is not recognized (Windows) | Add `C:\Program Files\PostgreSQL\16\bin` to PATH and open a new terminal. |
| Port 5432 already in use | Another Postgres is installed. Use that one only if you created `mimic` / `mimiciv` in it. Do not start a second server on the same port. |

A safe dictionary check once `d_items` is loaded (this does not scan `chartevents`):

```sql
SELECT itemid, label, unitname
FROM mimiciv_icu.d_items
WHERE itemid IN (220045, 220210, 220050, 220179, 220052, 220277, 223761, 223762)
ORDER BY itemid;
```

Do not run `SELECT *` on `chartevents` or `labevents`.

---

## 12. What never goes in GitHub

- `.env`
- The PhysioNet CSV or CSV.GZ files
- A `pg_dump` of `mimiciv`
- `artifacts/postgres_inventory.md` (it is gitignored; leave it that way)
- A screenshot that shows a `subject_id` next to clinical values

Cohort sizes from `COUNT(*)` on `patients` and `icustays` belong in the progress report. A patient row does not.

Join keys you should be able to say after the load: `subject_id` (patient), `hadm_id` (admission), `stay_id` (ICU stay). One ICU stay is one Sepsis-SAGE case. Age is `patients.anchor_age`. Lab itemids used later: lactate 50813, WBC 51300 or 51301, creatinine 50912, platelets 51265.
