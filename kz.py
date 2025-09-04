from pdfrw import PdfReader, PdfWriter, PageMerge
import sqlite3

# ========== CONNECT TO DATABASE ==========
conn = sqlite3.connect("kz.db")  # Database file
c = conn.cursor()

# ========== CREATE TABLES ==========

# Properties Table
c.execute("""
CREATE TABLE IF NOT EXISTS Properties (
    PropertyID INTEGER PRIMARY KEY AUTOINCREMENT,
    BuildingName TEXT NOT NULL,
    UnitNo TEXT NOT NULL,
    Location TEXT,
    Type TEXT,
    Owner TEXT,
    Status TEXT DEFAULT 'Vacant'
);
""")

# Tenants Table
c.execute("""
CREATE TABLE IF NOT EXISTS Tenants (
    TenantID INTEGER PRIMARY KEY AUTOINCREMENT,
    Name TEXT NOT NULL,
    Phone TEXT,
    Email TEXT,
    IDNumber TEXT,
    TenantType TEXT CHECK(TenantType IN ('Residential','Commercial')),
    TradeLicenseNo TEXT,
    PropertyID INTEGER,
    FOREIGN KEY (PropertyID) REFERENCES Properties(PropertyID)
);
""")

# Contracts Table
c.execute("""
CREATE TABLE IF NOT EXISTS Contracts (
    ContractID INTEGER PRIMARY KEY AUTOINCREMENT,
    TenantID INTEGER NOT NULL,
    PropertyID INTEGER NOT NULL,
    StartDate TEXT,
    EndDate TEXT,
    Rent REAL,
    FOREIGN KEY (TenantID) REFERENCES Tenants(TenantID),
    FOREIGN KEY (PropertyID) REFERENCES Properties(PropertyID)
);
""")

# ========== COMMIT AND CLOSE ==========
conn.commit()
conn.close()

print("✅ KZ Database initialized successfully!")

# Load the fillable template
template_pdf = "contract_template.pdf"
output_pdf = "tenant_contract.pdf"

# Data to insert
data = {
    'TenantName': "John Doe",
    'UnitNumber': "A-102",
    'RentAmount': "50000",
    'ContractType': "Tenant Contract",
    'StartDate': "01/09/2025",
    'EndDate': "31/08/2026"
}

# Fill PDF
pdf = PdfReader(template_pdf)
for page in pdf.pages:
    annotations = page['/Annots']
    if annotations:
        for annotation in annotations:
            if annotation['/T']:
                key = annotation['/T'][1:-1]  # field name
                if key in data:
                    annotation.update(
                        pdfrw.PdfDict(V='{}'.format(data[key]))
                    )

# Save output
PdfWriter().write(output_pdf, pdf)
print("Contract generated:", output_pdf)
# Breakdown Table
c.execute("""
CREATE TABLE IF NOT EXISTS Breakdowns (
    BreakdownID INTEGER PRIMARY KEY AUTOINCREMENT,
    TenantID INTEGER,
    PropertyID INTEGER,
    Type TEXT CHECK(Type IN ('Initial', 'Final')),
    SubmissionDate TEXT,
    RentAmount REAL,
    Status TEXT CHECK(Status IN ('Pending', 'Confirmed')),
    FOREIGN KEY (TenantID) REFERENCES Tenants(TenantID),
    FOREIGN KEY (PropertyID) REFERENCES Properties(PropertyID)
);
""")
