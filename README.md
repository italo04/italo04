<h1 align="center">Hi, I'm Italo Ramos</h1>

<p align="center">
  Computer Engineering student at PUCP in Lima, Peru.<br>
  I build backend and data projects, and I like proving that they work.
</p>

<p align="center">
  <a href="https://italo04.github.io/portafolio/">Portfolio</a> &nbsp;|&nbsp;
  <a href="https://www.linkedin.com/in/italo-mijail-ramos-diaz/">LinkedIn</a> &nbsp;|&nbsp;
  <a href="mailto:italomijail@gmail.com">Email</a> &nbsp;|&nbsp;
  <a href="https://italo04.github.io/portafolio/cv.pdf">CV (Spanish)</a>
</p>

<table align="center">
  <tr>
    <td valign="top"><img src="avatar-ascii.svg" width="370" alt="ASCII art of a hooded developer working in front of several screens"></td>
    <td valign="top"><img src="info-card.svg" width="490" alt="Italo Ramos: Computer Engineering student at PUCP, looking for an internship of 30 hours a week in Lima or remote. Focus on backend, data and cloud."></td>
  </tr>
</table>

I'm in my 9th term and looking for an **internship (30 h/week, Lima or remote)** in data, backend or cloud. I don't have years of experience yet, so each project below says what it does, how I checked it, and what it still lacks.

## Projects

### [Payments API that doesn't spend the same money twice](https://github.com/italo04/fintech-transaction-engine)

<a href="https://github.com/italo04/fintech-transaction-engine"><img src="assets/projects/race.svg" width="860" alt="Animation: 20 simultaneous requests try to withdraw the same 100 dollars. One is accepted, 19 are rejected and the balance ends at zero."></a>

The animation is one of the repo's tests: 20 transfers hit the same wallet at once and only one gets through. The API locks wallets in a fixed order to avoid deadlocks, and repeating a request with the same key doesn't charge twice.

- **Checked with:** 14 automated tests, all passing.
- **Still missing:** CI, and running the tests against PostgreSQL by default. Today they use SQLite unless you set a database URL.
- **Built with:** Python, FastAPI, SQLAlchemy, PostgreSQL, Docker

### [A pipeline that blocks insecure code](https://github.com/italo04/devsecops-pipeline)

<a href="https://github.com/italo04/devsecops-pipeline"><img src="assets/projects/pipeline.svg" width="860" alt="Timeline of a real run: seven security gates passed in 2 minutes and 8 seconds."></a>

Every pull request and every push to `main` goes through seven checks, from leaked passwords to vulnerabilities in the container image. If one of the first five fails, the image isn't even built. The chart uses the real times of one run.

- **Checked with:** 7 of 7 gates passing and 97% test coverage.
- **Still missing:** deploying to a real cluster. The Kubernetes files are scanned, not deployed.
- **Built with:** GitHub Actions, Gitleaks, Semgrep, Hadolint, Trivy, Syft, Docker

### [PaqRap: delivery routes that avoid closed streets](https://github.com/italo04/paqrap-urban-logistics-platform)

<a href="https://github.com/italo04/paqrap-urban-logistics-platform"><img src="assets/projects/detour.svg" width="860" alt="Illustration: a delivery truck goes around a closed street and reaches the customer."></a>

Team project of four people. I worked on the React map, street closures, the first version of vehicle breakdowns, support for several users at once, and the deployment with Docker, Nginx and AWS. My teammates wrote the route optimization algorithms (ant colony and tabu search).

- **My share:** 40 of 155 commits.
- **Still missing:** connecting the ant colony algorithm to the web app, which plans routes with tabu search today.
- **Built with:** Java, Spring Boot, React, Docker, Nginx, AWS

### [Bank customer churn, and a score too good to be true](https://github.com/italo04/plataforma-churn-segmentacion-financiera)

<a href="https://github.com/italo04/plataforma-churn-segmentacion-financiera"><img src="assets/projects/leak.svg" width="860" alt="Two timelines comparing a data cut made after the account was closed, which leaks the answer, with one made before."></a>

One command generates synthetic bank data (3,000 customers, 62,132 transactions), loads it into a star schema, groups customers and scores churn. The model reached a ROC-AUC of 0.998 because one variable already contained the answer. I documented the problem in the repo instead of presenting the number as a success.

- **Still missing:** retraining with an earlier cut-off date, and the Power BI report. The DAX measures are written, the `.pbix` is not.
- **Built with:** Python, SQL, scikit-learn, DAX

### More projects

| Project | What it is | Context |
|---|---|---|
| [dinov2-eurosat-lora](https://github.com/italo04/dinov2-eurosat-lora) | Classifies satellite images. Fine-tuning with LoRA gained about 2.3 points of macro-F1 on regions the model had never seen. | Team of 3, poster at WAIMLAp 2026 |
| [cusco-transit-delay-ml](https://github.com/italo04/cusco-transit-delay-ml) | Predicts bus delays in Cusco from GPS data, with an average error of 0.84 min against 1.32 for the baseline. | Team of 4, course project |
| [secure-cloud-infra](https://github.com/italo04/secure-cloud-infra) | AWS network in Terraform, plus a Python agent that blocks IPs after repeated failed logins. | Personal project |
| [mineguard-iot](https://github.com/italo04/mineguard-iot) | Early-warning design for underground mines, with simulated sensors. | Course project |
| [layerforge-microservices](https://github.com/italo04/layerforge-microservices) | Two Spring Boot services behind a gateway with service discovery. | Course lab |

My thesis is in progress: offline payments with IoT devices (ESP32, MQTT, Azure). The repo is private for now.

## Tools I've used

<img src="skills.svg" width="860" alt="Languages: Python, Java, JavaScript, Bash, C++. Backend and web: FastAPI, Spring Boot, SQLAlchemy, Pytest, React, Nginx. Data and ML: PostgreSQL, MySQL, SQLite, Pandas, NumPy, scikit-learn, PyTorch, Power BI. Cloud and CI: Docker, GitHub Actions, Terraform, AWS, Azure, Ubuntu, Git. Security: Trivy, Semgrep, Wireshark, OWASP.">

These come from projects and coursework, not from years in production.

## What I'm learning now

- **Cloud:** preparing for the AWS Cloud Practitioner exam (CLF-C02).
- **Data:** preparing for Microsoft's Power BI exam (PL-300).
- **Security:** practice labs on TryHackMe and Cisco Networking Academy.

## Activity

<img src="contrib-heatmap.svg" width="860" alt="Calendar of my public GitHub contributions over the last year">

A GitHub Action redraws this calendar every day. The scripts behind every image here are in [`scripts/`](scripts).

---

**¿Buscas practicante?** Escríbeme a [italomijail@gmail.com](mailto:italomijail@gmail.com) o revisa mi [CV en español](https://italo04.github.io/portafolio/cv.pdf).
