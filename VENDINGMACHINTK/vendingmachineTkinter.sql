
USE VendingMachineDB;
GO

SELECT
    TABLE_NAME
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_TYPE = 'BASE TABLE'
ORDER BY TABLE_NAME;
GO

////

USE VendingMachineDB;
GO

SELECT
    TABLE_NAME,
    COLUMN_NAME,
    DATA_TYPE,
    CHARACTER_MAXIMUM_LENGTH,
    IS_NULLABLE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME IN (
    'machine_product',
    'machine_denominaton',
    'machine_purchaselog'
)
ORDER BY TABLE_NAME, ORDINAL_POSITION;
GO

/////

USE VendingMachineDB;
GO

SELECT
    TABLE_NAME,
    COLUMN_NAME,
    DATA_TYPE,
    IS_NULLABLE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'machine_denomination'
ORDER BY ORDINAL_POSITION;
GO

////


USE VendingMachineDB;
GO

SELECT
    t.name AS TableName,
    c.name AS ColumnName,
    ty.name AS DataType,
    c.is_identity AS IsIdentity,
    CASE
        WHEN pk.column_id IS NOT NULL THEN 'PRIMARY KEY'
        ELSE ''
    END AS KeyType
FROM sys.tables t
JOIN sys.columns c
    ON t.object_id = c.object_id
JOIN sys.types ty
    ON c.user_type_id = ty.user_type_id
LEFT JOIN (
    SELECT
        ic.object_id,
        ic.column_id
    FROM sys.indexes i
    JOIN sys.index_columns ic
        ON i.object_id = ic.object_id
        AND i.index_id = ic.index_id
    WHERE i.is_primary_key = 1
) pk
    ON c.object_id = pk.object_id
    AND c.column_id = pk.column_id
WHERE t.name IN (
    'machine_product',
    'machine_denomination',
    'machine_purchaselog'
)
ORDER BY t.name, c.column_id;
GO

////


USE VendingMachineDB;
GO

SELECT
    fk.name AS ForeignKeyName,
    OBJECT_NAME(fk.parent_object_id) AS TableName,
    COL_NAME(
        fkc.parent_object_id,
        fkc.parent_column_id
    ) AS ColumnName,
    OBJECT_NAME(fk.referenced_object_id) AS ReferencedTable,
    COL_NAME(
        fkc.referenced_object_id,
        fkc.referenced_column_id
    ) AS ReferencedColumn
FROM sys.foreign_keys fk
JOIN sys.foreign_key_columns fkc
    ON fk.object_id = fkc.constraint_object_id;
GO

USE VendingMachineDB;

SELECT *
FROM machine_product;

SELECT DISTINCT category
FROM machine_product;

SELECT *
FROM machine_product
ORDER BY id DESC;

SELECT *
FROM machine_product
WHERE id = 9;

USE VendingMachineDB;
GO

SELECT *
FROM dbo.machine_product;

USE VendingMachineDB;
GO

SELECT *
FROM dbo.machine_product
WHERE id = 9;

USE VendingMachineDB;
GO

SELECT *
FROM dbo.machine_product
WHERE id = 9;

USE VendingMachineDB;

SELECT *
FROM dbo.machine_denomination;

USE VendingMachineDB;

SELECT * 
FROM machine_denomination;

USE VendingMachineDB;
GO

CREATE TABLE machine_cashinventory (
    denomination_id INT PRIMARY KEY,
    quantity INT NOT NULL DEFAULT 0,

    CONSTRAINT FK_CashInventory_Denomination
        FOREIGN KEY (denomination_id)
        REFERENCES machine_denomination(id),

    CONSTRAINT CK_CashInventory_Quantity
        CHECK (quantity >= 0)
);
GO

INSERT INTO machine_cashinventory (denomination_id, quantity)
SELECT id, 0
FROM machine_denomination;
GO

SELECT * FROM machine_cashinventory;

USE VendingMachineDB;
GO

EXEC sp_help 'machine_denomination';

USE VendingMachineDB;
GO

CREATE TABLE machine_cashinventory (
    denomination_id BIGINT PRIMARY KEY,
    quantity INT NOT NULL DEFAULT 0,

    CONSTRAINT FK_CashInventory_Denomination
        FOREIGN KEY (denomination_id)
        REFERENCES machine_denomination(id),

    CONSTRAINT CK_CashInventory_Quantity
        CHECK (quantity >= 0)
);
GO

INSERT INTO machine_cashinventory (denomination_id, quantity)
SELECT id, 0
FROM machine_denomination;
GO

//

SELECT
    ci.denomination_id,
    d.value,
    d.money_type,
    ci.quantity
FROM machine_cashinventory ci
JOIN machine_denomination d
    ON ci.denomination_id = d.id
ORDER BY d.id;

//

-- Check product stock
SELECT * 
FROM machine_product
WHERE id = 9;

-- Check cash inventory
SELECT
    d.value,
    d.money_type,
    ci.quantity
FROM machine_cashinventory ci
JOIN machine_denomination d
    ON ci.denomination_id = d.id
ORDER BY d.id;

-- Check purchase history
SELECT *
FROM machine_purchaselog
ORDER BY id DESC;