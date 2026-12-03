# Veritabanı Şeması / ER Diyagramı (Kart #3)

```mermaid
erDiagram
    VEHICLES ||--o{ MAINTENANCE_RECORDS : "sahiptir"
    VEHICLES {
        int id PK
        text plate UK "Plaka (benzersiz)"
        text brand
        text model
        int year
        int km "Güncel km"
        text created_at
    }
    MAINTENANCE_RECORDS {
        int id PK
        int vehicle_id FK "ON DELETE CASCADE"
        text maintenance_type
        text maintenance_date
        int km
        real cost
        text service_provider
        text notes
        text next_maintenance_date "Hatırlatma (opsiyonel)"
        int next_maintenance_km "Hatırlatma (opsiyonel)"
        text created_at
    }
```

Bir araç birden çok bakım kaydına sahip olabilir (1-N). Araç silinirse kayıtları da silinir.
