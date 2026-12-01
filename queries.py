from orm import Track, Album, Customer, Invoice, InvoiceItem

from datetime import datetime
from sqlalchemy import select, func, update


from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

db_path = Path(__file__).resolve().with_name("chinook.db")
engine = create_engine(f"sqlite:///{db_path.as_posix()}")


stmt = select(Invoice.InvoiceDate, Invoice.BillingAddress).where(
    Invoice.InvoiceDate >= datetime(2012, 1, 1),
    Invoice.InvoiceDate < datetime(2014, 1, 1),
    Invoice.BillingCountry == "Canada",
)

with Session(engine) as session:
    rows_1 = session.execute(stmt).all()
    


total = func.sum(Invoice.Total).label("total")

stmt = (
    select(Customer.FirstName, Customer.LastName, Customer.Email, total)
    .join(Invoice, Customer.CustomerId == Invoice.CustomerId)
    .group_by(Customer.CustomerId)
    .order_by(total.desc())
    .limit(10)
)

with Session(engine) as session:
    rows_2 = session.execute(stmt).all()

popular = (
    select(Album.AlbumId)
    .join(Track, Track.AlbumId == Album.AlbumId)
    .join(InvoiceItem, InvoiceItem.TrackId == Track.TrackId)
    .group_by(Album.AlbumId)
    .having(func.count() > 10)
)

stmt = (
    update(Track)
    .where(Track.AlbumId.in_(popular))
    .values(UnitPrice=Track.UnitPrice * 1.05)
)

session.execute(stmt)
session.commit()


# YOUR CODE HERE
