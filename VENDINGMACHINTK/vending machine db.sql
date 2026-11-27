USE VendingMachineDB;

-- Display existing product records
SELECT *
FROM machine_product;

-- Check the categories currently stored
SELECT DISTINCT category
FROM machine_product;