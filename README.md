# AWS Cloud Fun Facts

Aplikasi serverless di AWS yang menampilkan fakta cloud acak. (Dalam pengerjaan)

## Keamanan: izin minimum

Awalnya Lambda ditolak saat membaca tabel karena role-nya belum punya izin.

![Lambda ditolak sebelum diberi izin](docs/02-access-denied.png)

Saya menambahkan policy yang hanya mengizinkan `dynamodb:GetItem` pada tabel `CloudFacts` ([iam-policy.json](iam-policy.json)), lalu fungsinya berhasil.

![Lambda berhasil setelah diberi izin](docs/03-access-granted.png)