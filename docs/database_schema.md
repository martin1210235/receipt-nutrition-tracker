# Esquema de base de datos

```mermaid
erDiagram
    UserProfile ||--o{ ConsumptionEvent : "consume (indirectamente)"
    Receipt ||--o{ ReceiptItem : contiene
    Product ||--o{ ReceiptItem : identifica
    ReceiptItem ||--o{ ConsumptionEvent : genera

    UserProfile {
        int id PK
        string name
        float daily_calorie_target
        float daily_protein_target_g
        float daily_carbs_target_g
        float daily_fat_target_g
        text dietary_restrictions
        text dislikes
    }

    Product {
        int id PK
        string barcode
        string name
        string brand
        string source
        float calories_per_100
        float protein_per_100
        float carbs_per_100
        float fat_per_100
    }

    Receipt {
        int id PK
        string store_name
        date purchase_date
        string image_path
        text raw_ocr_text
    }

    ReceiptItem {
        int id PK
        int receipt_id FK
        int product_id FK
        string raw_text
        float quantity_bought
        float quantity_remaining
        float match_confidence
    }

    ConsumptionEvent {
        int id PK
        int receipt_item_id FK
        float quantity_consumed
        float calories
        float protein_g
        float carbs_g
        float fat_g
        datetime consumed_at
    }
```

Todas las cantidades nutricionales (`calories_per_100`, etc.) se expresan por 100 g/ml, el
estándar de Open Food Facts, para no tener que reconvertir unidades al mezclar fuentes.
