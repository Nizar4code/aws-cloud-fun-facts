# AWS Cloud Fun Facts

[![English](https://img.shields.io/badge/lang-EN-blue)](README.md) [![Bahasa Indonesia](https://img.shields.io/badge/lang-ID-red)](README.id.md)

Aplikasi web serverless yang menampilkan fakta cloud acak. Backend berjalan di AWS (API Gateway, Lambda, DynamoDB), sedangkan halaman web di-hosting di GitHub Pages dan di-deploy otomatis dengan GitHub Actions.

**Demo:** https://nizar4code.github.io/aws-cloud-fun-facts/

## Arsitektur

![Diagram arsitektur AWS Cloud Fun Facts](docs/architecture.png)

## Tech stack

| Bagian | Teknologi |
|---|---|
| Frontend | HTML, CSS, JavaScript (`fetch`), di-hosting di GitHub Pages |
| API | Amazon API Gateway (HTTP API), route `GET /fun-fact` |
| Logika | AWS Lambda (Python, boto3) |
| Data | Amazon DynamoDB, tabel `CloudFacts` |
| Keamanan | IAM role dengan izin minimum, CORS untuk satu origin |
| Monitoring | Amazon CloudWatch Logs |
| CI/CD | GitHub Actions (mempublikasikan folder `web/`) |

Semua resource AWS berada di region **Asia Pacific (Sydney) `ap-southeast-2`**.

## Cara kerja

1. Pengguna menekan tombol **Tampilkan fakta**.
2. Halaman memanggil `GET /fun-fact` di API Gateway.
3. Lambda memilih ID acak (`01`–`05`), lalu mengambil fakta dari tabel `CloudFacts` dengan `GetItem`.
4. Lambda mengembalikan JSON seperti `{"fact": "Amazon DynamoDB diluncurkan pada Januari 2012."}`.

![Respons API](docs/01-api-response.png)

## Keamanan: izin minimum

Awalnya Lambda ditolak saat membaca tabel karena role-nya belum punya izin.

![Lambda ditolak sebelum diberi izin](docs/02-access-denied.png)

Saya menambahkan policy yang hanya mengizinkan `dynamodb:GetItem` pada tabel `CloudFacts` ([iam-policy.json](iam-policy.json)), lalu fungsinya berhasil.

![Lambda berhasil setelah diberi izin](docs/03-access-granted.png)

## Kendala: CORS

Setelah halaman online di GitHub Pages, tombolnya gagal menampilkan fakta. Console browser menunjukkan request ke API sebenarnya berhasil (`200 OK`), tetapi browser memblokir responsnya karena API tidak mengirim header `Access-Control-Allow-Origin`.

![Request diblokir CORS](docs/04-cors-blocked.png)

Saya mengatur CORS di API Gateway agar hanya mengizinkan origin `https://nizar4code.github.io` dengan method `GET`, bukan `*`, supaya situs lain tidak bisa memakai API ini dari browser pengunjungnya.

![Fakta berhasil tampil setelah CORS diatur](docs/05-cors-allowed.png)

## Pengendalian biaya

Aplikasi ini sepenuhnya serverless, jadi tidak ada biaya saat tidak dipakai; biaya hanya muncul dari request yang benar-benar terjadi. Supaya tetap begitu:

- **Throttling API:** stage `$default` hanya menerima maksimal 2 request per detik (burst 5). Request di atas batas ditolak dengan `429 Too Many Requests` sebelum sampai ke Lambda atau DynamoDB.
- **DynamoDB on-demand:** tabel ditagih per request, tanpa kapasitas yang dipesan sepanjang waktu.
- **Masa simpan log:** log Lambda di CloudWatch disimpan 1 minggu, bukan selamanya.
- **Notifikasi budget:** zero-spend budget di AWS Budgets mengirim email begitu ada biaya sekecil apa pun.

## Cara deploy

1. **DynamoDB:** buat tabel `CloudFacts` dengan partition key `FactID` (String), lalu isi datanya:
   ```bash
   aws dynamodb batch-write-item --request-items file://facts.json --region ap-southeast-2
   ```
2. **IAM:** buat role untuk Lambda dengan izin dasar menulis log (`AWSLambdaBasicExecutionRole`) dan policy dari [iam-policy.json](iam-policy.json). Ganti `123456789012` dengan Account ID milikmu.
3. **Lambda:** buat fungsi Python dengan kode [lambda_function.py](lambda_function.py), handler `lambda_function.lambda_handler`, dan role dari langkah 2.
4. **API Gateway:** buat HTTP API dengan route `GET /fun-fact` yang terhubung ke Lambda, lalu atur CORS untuk origin tempat halaman di-hosting.
5. **Frontend:** ganti `API_URL` di [web/index.html](web/index.html) dengan URL API-mu. Di **Settings → Pages**, pilih **Source: GitHub Actions**, lalu push ke `main`. Workflow [pages.yml](.github/workflows/pages.yml) akan mempublikasikan folder `web/`.

## Rencana pengembangan

- Memindahkan hosting ke AWS Amplify (konfigurasi [amplify.yml](amplify.yml) sudah disiapkan) setelah verifikasi akun AWS selesai.
- Menulis infrastruktur sebagai kode (CloudFormation atau Terraform) agar seluruh stack bisa dibuat ulang dengan satu perintah.
- Mengganti jumlah fakta yang masih ditulis langsung di kode (`TOTAL_FACTS = 5`) agar fakta baru di tabel otomatis ikut tampil.