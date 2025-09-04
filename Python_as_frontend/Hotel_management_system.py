#!/usr/bin/env python3
"""
Hotel Management System - Cleaned & Production-ready CLI
Preserves original menu flow, but uses parameterized queries, commits, and error handling.
"""

import mysql.connector
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
import sys

# ---------------------------
# Configuration - edit if necessary
# ---------------------------
DB_CONFIG = {
    "host": "localhost",
    "database": "hotel",
    "user": "root",
    "password": ""
}

# Global settings loaded from DB
hotel_name = ""
addr = ""
phone = ""
email = ""
gst = 0.0
st = 0.0


# ---------------------------
# Utilities
# ---------------------------
def get_connection():
    """Return a new DB connection using DB_CONFIG."""
    return mysql.connector.connect(**DB_CONFIG)


def clear():
    """Simple screen clear (keeps original behaviour: many blank lines)."""
    print("\n" * 65)


def prompt_anykey(msg="\n\n\n Press any key to continue...."):
    try:
        input(msg)
    except KeyboardInterrupt:
        pass


def to_int(val, default=None):
    try:
        return int(val)
    except (ValueError, TypeError):
        return default


def to_float(val, default=None):
    try:
        return float(val)
    except (ValueError, TypeError):
        return default


def parse_date_iso(s: str):
    """Parse date in yyyy-mm-dd format; return datetime.date or None."""
    try:
        return date.fromisoformat(s)
    except Exception:
        return None


# ---------------------------
# Settings loader
# ---------------------------
def settings():
    """Load system settings from setting table into globals."""
    global hotel_name, addr, phone, email, gst, st
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM setting;")
        rows = cursor.fetchall()
        for row in rows:
            # expecting columns: id, field_name, value  (based on your original code)
            if len(row) >= 3:
                field = str(row[1]).lower()
                val = row[2]
                if field == "hotel_name":
                    hotel_name = str(val)
                elif field == "address":
                    addr = str(val)
                elif field == "phone":
                    phone = str(val)
                elif field == "email":
                    email = str(val)
                elif field == "gst":
                    try:
                        gst = float(val)
                    except Exception:
                        gst = 0.0
                elif field == "st":
                    try:
                        st = float(val)
                    except Exception:
                        st = 0.0
    except mysql.connector.Error as e:
        print("Error loading settings:", e)
    finally:
        if conn:
            conn.close()


# ---------------------------
# Basic checks
# ---------------------------
def room_exist(room_no):
    """Return room record tuple or None. Order: id, room_no, room_type, room_rent, room_bed, status"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM rooms WHERE room_no = %s;", (room_no,))
        return cursor.fetchone()
    except mysql.connector.Error as e:
        print("DB error in room_exist:", e)
        return None
    finally:
        if conn:
            conn.close()


def customer_exist(cust_no):
    """Return customer record tuple or None. Order assumed: id,name,address,phone,email,id_proof,id_proof_no,males,females,children"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM customer WHERE id = %s;", (cust_no,))
        return cursor.fetchone()
    except mysql.connector.Error as e:
        print("DB error in customer_exist:", e)
        return None
    finally:
        if conn:
            conn.close()


# ---------------------------
# Room functions
# ---------------------------
def add_room():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        clear()
        print("Add New Room - Screen")
        print("-" * 120)
        room_no = input("\n Enter Room No :").strip()
        if room_no == "":
            print("Room No cannot be empty.")
            prompt_anykey()
            return
        room_type = input("\n Enter Room Type( AC/DELUX/Super Delux/Queen Delight/ Kings Special/Super Rich Special) :").strip()
        room_rent_raw = input("\n Enter Room Rent (INR) :").strip()
        room_bed = input("\n Enter Room Bed Type(Single/Double/Triple) :").strip()

        rent = to_float(room_rent_raw)
        if rent is None:
            print("Invalid rent value.")
            prompt_anykey()
            return

        if room_exist(room_no) is None:
            try:
                cursor.execute(
                    "INSERT INTO rooms(room_no, room_type, room_rent, room_bed, status) VALUES (%s, %s, %s, %s, %s);",
                    (room_no, room_type.upper(), rent, room_bed.upper(), "free"),
                )
                conn.commit()
                print("\nRoom added successfully.")
            except mysql.connector.Error as e:
                print("Failed to insert room:", e)
        else:
            print(f"\nRoom No {room_no} already exists in our database")
        prompt_anykey()
    finally:
        if conn:
            conn.close()


def modify_room():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        clear()
        print(" Change Room Information ")
        print("*" * 120)
        print("1.   Room Type")
        print("2.   Room Rent")
        print("3.   Room Bed")
        choice = to_int(input("Enter your choice :"))
        field_name = None
        if choice == 1:
            field_name = "room_type"
        elif choice == 2:
            field_name = "room_rent"
        elif choice == 3:
            field_name = "room_bed"
        else:
            print("Invalid choice.")
            prompt_anykey()
            return

        room_no = input("Enter room No :").strip()
        if room_no == "":
            print("Room no cannot be empty.")
            prompt_anykey()
            return
        value = input("Enter new value :").strip()
        if value == "":
            print("Value cannot be empty.")
            prompt_anykey()
            return

        # if updating numeric field, cast
        if field_name == "room_rent":
            rent = to_float(value)
            if rent is None:
                print("Invalid rent value.")
                prompt_anykey()
                return
            params = (rent, room_no)
        else:
            params = (value.upper(), room_no)

        try:
            cursor.execute(f"UPDATE rooms SET {field_name} = %s WHERE room_no = %s;", params)
            conn.commit()
            print("\nRecord Updated.")
        except mysql.connector.Error as e:
            print("Update failed:", e)
        prompt_anykey()
    finally:
        if conn:
            conn.close()


# ---------------------------
# Customer functions
# ---------------------------
def add_customer():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        clear()
        print("Add New Customer - Screen")
        print("-" * 120)
        name = input("\n Enter Customer Name :").strip()
        address = input("\n Enter Customer Address:").strip()
        phone_v = input("\n Enter Customer Phone NO :").strip()
        email_v = input("\n Enter Customer Email ID :").strip()
        id_proof = input("\n Enter Customer ID(Aadhar/Passport/DL/VoterID)  :").strip()
        id_proof_no = input("\n Enter Customer ID proof NO :").strip()
        males = to_int(input("\n Enter Total Males :").strip(), 0)
        females = to_int(input("\n Enter Total Females :").strip(), 0)
        children = to_int(input("\n Enter Total Childeren :").strip(), 0)

        if name == "":
            print("Name is required.")
            prompt_anykey()
            return

        try:
            cursor.execute(
                "INSERT INTO customer(name, address, phone, email, id_proof, id_proof_no, males, females, children) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s);",
                (name, address.upper(), phone_v, email_v.upper(), id_proof.upper(), id_proof_no.upper(), males, females, children),
            )
            conn.commit()
            print("\nCustomer added successfully.")
        except mysql.connector.Error as e:
            print("Failed to add customer:", e)
        prompt_anykey()
    finally:
        if conn:
            conn.close()


def modify_customer():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        clear()
        print(" Change Customer Information ")
        print("*" * 120)
        print("1.   Name")
        print("2.   Address")
        print("3.   Phone No")
        print("4.   Email ID")
        print("5.   ID Proof")
        print("6.   ID Proof No")
        print("7.   Males")
        print("8.   Females")
        print("9.   Childeren")
        choice = to_int(input("Enter your choice :"))
        mapping = {
            1: "name",
            2: "address",
            3: "phone",
            4: "email",
            5: "id_proof",
            6: "id_proof_no",
            7: "males",
            8: "females",
            9: "children"
        }
        field_name = mapping.get(choice)
        if not field_name:
            print("Invalid choice.")
            prompt_anykey()
            return

        cust_no = input("Enter Customer No :").strip()
        if cust_no == "":
            print("Customer No required.")
            prompt_anykey()
            return
        value = input("Enter new value :").strip()
        if value == "":
            print("Value required.")
            prompt_anykey()
            return

        # Convert numeric fields
        if field_name in ("males", "females", "children"):
            val = to_int(value)
            if val is None:
                print("Invalid numeric value.")
                prompt_anykey()
                return
            params = (val, cust_no)
        else:
            # uppercase address/id_proof and id_proof_no similar to original
            if field_name in ("address", "id_proof", "id_proof_no", "email"):
                value_to_use = value.upper()
            else:
                value_to_use = value
            params = (value_to_use, cust_no)

        try:
            cursor.execute(f"UPDATE customer SET {field_name} = %s WHERE id = %s;", params)
            conn.commit()
            print("\nRecord Updated.")
        except mysql.connector.Error as e:
            print("Update failed:", e)
        prompt_anykey()
    finally:
        if conn:
            conn.close()


# ---------------------------
# Booking & billing
# ---------------------------
def room_booking():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        room_id = input("Enter room no to book :").strip()
        cust_id = input("Enter customer ID :").strip()
        date_of_occ_raw = input("Enter date of occupancy (yyyy-mm-dd) :").strip()
        advance_raw = input("Enter advance amount :").strip()

        if not room_id or not cust_id or not date_of_occ_raw:
            print("Room no, customer id, and date of occupancy are required.")
            prompt_anykey()
            return

        doo = parse_date_iso(date_of_occ_raw)
        if doo is None:
            print("Invalid date format. Use yyyy-mm-dd.")
            prompt_anykey()
            return

        advance = to_float(advance_raw, 0.0) or 0.0

        room = room_exist(room_id)
        cust = customer_exist(cust_id)

        if room is None:
            print("Room does not exist.")
            prompt_anykey()
            return
        if cust is None:
            print("Customer does not exist. Please add customer first.")
            prompt_anykey()
            return

        # room tuple order: id (0), room_no (1), room_type (2), room_rent (3), room_bed (4), status (5)
        status = room[5]
        if status == "free":
            try:
                # set room to occupied and insert booking
                cursor.execute("UPDATE rooms SET status = %s WHERE id = %s;", ("occupied", room[0]))
                cursor.execute(
                    "INSERT INTO booking(room_id, cust_id, doo, advance) VALUES (%s, %s, %s, %s);",
                    (room[0], cust_id, doo, advance),
                )
                conn.commit()
                print(f"\nRoom no {room_id} booked for customer {cust_id}.")
            except mysql.connector.Error as e:
                print("Booking failed:", e)
        else:
            print("\nRoom is not available for booking. Right now it is :", status)
        prompt_anykey()
    finally:
        if conn:
            conn.close()


def bill_generation():
    global gst, st
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        room_id = input("Enter room no to book :").strip()
        cust_id = input("Enter customer ID :").strip()

        if not room_id or not cust_id:
            print("Room id and customer id required.")
            prompt_anykey()
            return

        # find active booking for this room and customer with dol IS NULL
        try:
            cursor.execute(
                "SELECT * FROM booking WHERE cust_id = %s AND room_id = %s AND dol IS NULL;",
                (cust_id, room_id),
            )
            booking = cursor.fetchone()
        except mysql.connector.Error as e:
            print("DB error:", e)
            prompt_anykey()
            return

        if booking is None:
            print("No active booking found for that customer and room.")
            prompt_anykey()
            return

        clear()
        print("Bill Generation ")
        print("-" * 100)

        # booking tuple order (based on earlier usage): book_id (0), room_id (1), cust_id (2), doo (3), dol (4), advance (5)
        book_id = booking[0]
        doo = booking[3]
        advance = booking[5] or 0.0

        # fetch room to get rent
        room = None
        try:
            cursor.execute("SELECT * FROM rooms WHERE id = %s;", (room_id,))
            room = cursor.fetchone()
            # If rooms table uses room_no and id mapping differently, attempt fallback
            if room is None:
                # Try lookup by room_no
                cursor.execute("SELECT * FROM rooms WHERE room_no = %s;", (room_id,))
                room = cursor.fetchone()
        except mysql.connector.Error as e:
            print("DB error fetching room:", e)
            prompt_anykey()
            return

        if room is None:
            print("Room record not found.")
            prompt_anykey()
            return

        rent = room[3]
        if rent is None:
            rent = 0.0

        # If doo is a string from DB convert to date if necessary
        if isinstance(doo, datetime):
            doo_date = doo.date()
        elif isinstance(doo, str):
            doo_date = parse_date_iso(doo)
            if doo_date is None:
                # fallback: try parsing as datetime
                try:
                    doo_date = datetime.fromisoformat(doo).date()
                except Exception:
                    doo_date = date.today()
        else:
            doo_date = doo

        dol = date.today()
        total_days = (dol - doo_date).days
        if total_days <= 0:
            total_days = 1  # at least one day

        amount = total_days * float(rent)
        gst_amount = amount * float(gst) / 100.0
        st_amount = amount * float(st) / 100.0
        payable_amount = amount - float(advance) + gst_amount + st_amount

        print("Date of Occupancy :", doo_date, "\nDate of Leaving :", dol)
        print("Total Payable Days : ", total_days)
        print("Room Rent Per Day : ", rent)
        print("Total Amount  :", f"{amount:.2f}")
        print("Advance :", advance, f"\nGST ({gst}) : {gst_amount:.2f}", f"\nService Tax ({st}) : {st_amount:.2f}")
        print("Amount Payable :", f"{payable_amount:.2f}")

        # update room status to free and update booking dol, and insert bill
        try:
            # Set room status = free (rooms table uses room_no in original update)
            # Try updating by room_no first, else use id
            cursor.execute("UPDATE rooms SET status = %s WHERE room_no = %s;", ("free", room_id))
            # If no rows affected, try updating by id
            if cursor.rowcount == 0 and room:
                cursor.execute("UPDATE rooms SET status = %s WHERE id = %s;", ("free", room[0]))

            cursor.execute("UPDATE booking SET dol = %s WHERE room_id = %s AND cust_id = %s AND dol IS NULL;", (dol, room_id, cust_id))
            cursor.execute(
                "INSERT INTO bill(book_id, amount, bill_date, gst, st) VALUES (%s, %s, %s, %s, %s);",
                (book_id, float(payable_amount), dol, float(gst), float(st)),
            )
            conn.commit()
            print("\nBilling complete and saved.")
        except mysql.connector.Error as e:
            print("Failed to finalize billing:", e)
        prompt_anykey()
    finally:
        if conn:
            conn.close()


# ---------------------------
# Search functions
# ---------------------------
def search_rooms():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        room_no = input("Enter Room No :").strip()
        if room_no == "":
            print("Room No required.")
            prompt_anykey()
            return
        cursor.execute("SELECT * FROM rooms WHERE room_no = %s;", (room_no,))
        record = cursor.fetchone()
        clear()
        if record:
            print("Room Status")
            print("*" * 120)
            # original prints indices: room_no at index 1, rent at index 3, bed index 4, status index 5
            print("Room NO :", record[1])
            print("Room Rent :", record[3])
            print("Room Bed :", record[4])
            print("Room Status :", record[5])
        else:
            print("No room found with that number.")
        prompt_anykey()
    except mysql.connector.Error as e:
        print("DB error:", e)
        prompt_anykey()
    finally:
        if conn:
            conn.close()


def search_customer():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        clear()
        print("Search Customer DataBase")
        print("*" * 120)
        print("1.   Customer Name")
        print("2.   Customer Address")
        print("3.   Customer Phone")
        print("4.   Customer Email")
        print("5.   Address Proof")
        print("6.   Address Proof ID")
        choice = to_int(input("Enter your choice : "), 0)
        mapping = {
            1: "name",
            2: "address",
            3: "phone",
            4: "email",
            5: "id_proof",
            6: "id_proof_no"
        }
        field_name = mapping.get(choice)
        if not field_name:
            print("Invalid choice.")
            prompt_anykey()
            return
        value = input("Enter value that you want to search :").strip()
        if value == "":
            print("Search value required.")
            prompt_anykey()
            return

        if field_name in ("id_proof_no",):
            # numeric equality maybe - but keep as string equality to be safe
            cursor.execute(f"SELECT * FROM customer WHERE {field_name} = %s;", (value,))
        else:
            cursor.execute(f"SELECT * FROM customer WHERE {field_name} LIKE %s;", (f"%{value}%",))
        records = cursor.fetchall()
        clear()
        print(f"Search Result for {field_name} = {value}")
        print("*" * 140)
        print("{:4s} {:20s} {:30s} {:15s} {:30s} {:20s} {:15s}".format("ID", "Name", "Address", "Phone", "Email", "ID Used", "ID No"))
        for record in records:
            # original formatting used positions: id(0), name(1), address(2), phone(3), email(4), id_proof(5), id_proof_no(6)
            print("{:<4d} {:20s} {:30s} {:15s} {:30s} {:20s} {:15s}".format(
                record[0],
                str(record[1])[:20],
                str(record[2])[:30],
                str(record[3])[:15],
                str(record[4])[:30],
                str(record[5])[:20],
                str(record[6])[:15],
            ))
        prompt_anykey()
    except mysql.connector.Error as e:
        print("DB error:", e)
        prompt_anykey()
    finally:
        if conn:
            conn.close()


def search_booking():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cust_no = input("Enter Customer No :").strip()
        if cust_no == "":
            print("Customer No required.")
            prompt_anykey()
            return
        sql = (
            "SELECT book_id, r.room_no, c.name, doo, advance "
            "FROM booking b JOIN customer c ON b.cust_id = c.id JOIN rooms r ON b.room_id = r.id "
            "WHERE b.cust_id = %s AND dol IS NULL;"
        )
        cursor.execute(sql, (cust_no,))
        records = cursor.fetchall()
        clear()
        print(f"Booking information for customer ID :{cust_no}")
        print("{:6s} {:8s} {:20s} {:12s} {:10s}".format("ID", "RoomID", "Customer Name", "Date of Occupancy", "Advance"))
        print("*" * 140)
        for record in records:
            # record: book_id, room_no, name, doo, advance
            print("{:<6d} {:<8s} {:20s} {:12s} {:10.2f}".format(
                record[0], str(record[1]), str(record[2])[:20], str(record[3]), float(record[4] or 0.0)
            ))
        prompt_anykey()
    except mysql.connector.Error as e:
        print("DB error:", e)
        prompt_anykey()
    finally:
        if conn:
            conn.close()


def search_bills():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        bill_no = input("Enter Bill No :").strip()
        if bill_no == "":
            print("Bill no required.")
            prompt_anykey()
            return
        sql = (
            "SELECT bill.bill_id, bill.amount, bill.bill_date, bill.gst, bill.st, b.book_id, b.doo, b.dol, b.advance, "
            "c.name, c.address, c.phone, c.email, r.room_no "
            "FROM bill "
            "JOIN booking b ON bill.book_id = b.book_id "
            "JOIN customer c ON b.cust_id = c.id "
            "JOIN rooms r ON b.room_id = r.id "
            "WHERE bill.bill_id = %s;"
        )
        cursor.execute(sql, (bill_no,))
        record = cursor.fetchone()
        clear()
        if not record:
            print("No bill found with that id.")
            prompt_anykey()
            return
        print(f"Bill information for Bill No :{bill_no}")
        print("*" * 140)
        print("Bill NO ", record[0])
        print("Amount ", record[1])
        print("Bill Date ", record[2])
        print("GST Charged ", record[3])
        print("Service Tax Charged ", record[4])
        print("Booking ID ", record[5])
        print("Room Used ID ", record[13])
        print("Date of Occupancy ", record[6])
        print("Date of Leaving ", record[7])
        print("Advance Paid ", record[8])
        print("Customer Name ", record[9])
        print("Customer Address ", record[10])
        print("Customer Phone ", record[11])
        print("Customer Email ID ", record[12])
        prompt_anykey()
    except mysql.connector.Error as e:
        print("DB error:", e)
        prompt_anykey()
    finally:
        if conn:
            conn.close()


def search_menu():
    while True:
        clear()
        print(" Search Menu")
        print("*" * 120)
        print("\n1.  Room Status")
        print("\n2.  Booking Status")
        print("\n3.  customer Details")
        print("\n4.  Bills")
        print("\n5.  Back to Main Menu")
        print("\n\n")
        choice = to_int(input("Enter your choice ...: "), 0)
        if choice == 1:
            search_rooms()
        elif choice == 2:
            search_booking()
        elif choice == 3:
            search_customer()
        elif choice == 4:
            search_bills()
        elif choice == 5:
            break
        else:
            print("Invalid choice.")
            prompt_anykey()


# ---------------------------
# Reports
# ---------------------------
def report_room_status():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM rooms;")
        records = cursor.fetchall()
        clear()
        print(" Rooms Status - Report")
        print("-" * 120)
        print("{:10s} {:10s} {:20s} {:20s} {:>40s} {:>30s}".format('Room ID', 'Room No', 'Room Type', 'Rent', 'Bedding', 'Status'))
        for idr, no, rtype, rent, bed, status in records:
            print("{:<10d} {:<10s} {:20s} {:<7.2f} {:>40s} {:>30s}".format(int(idr), str(no), str(rtype), float(rent or 0.0), str(bed), str(status)))
        prompt_anykey()
    except mysql.connector.Error as e:
        print("DB error:", e)
        prompt_anykey()
    finally:
        if conn:
            conn.close()


def report_booking_status():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = (
            "SELECT b.book_id, r.room_no, b.doo, b.dol, b.advance, c.name, c.address, c.phone "
            "FROM booking b "
            "JOIN customer c ON b.cust_id = c.id "
            "JOIN rooms r ON b.room_id = r.id "
            "WHERE b.dol IS NULL;"
        )
        cursor.execute(sql)
        records = cursor.fetchall()
        clear()
        print(" Booking Status - Report")
        print("-" * 120)
        print("{:10s} {:10s} {:20s} {:20s} {:>30s} {:20s} {:30s} {:15s}".format(
            'Booking ID', 'Room No', 'DOO', 'DOL', 'Advance', 'Name', 'Address', 'Phone'))
        for idr, no, doo, dol, advance, name, addr, phone_v in records:
            print("{:10d} {:10s} {:20s} {:20s} {:10.2f} {:20s} {:30s} {:15s}".format(
                int(idr), str(no), str(doo), str(dol), float(advance or 0.0), str(name)[:20], str(addr)[:30], str(phone_v)[:15]
            ))
        prompt_anykey()
    except mysql.connector.Error as e:
        print("DB error:", e)
        prompt_anykey()
    finally:
        if conn:
            conn.close()


def report_todays_collection():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        today = date.today()
        sql = "SELECT SUM(amount) FROM bill WHERE bill_date = %s;"
        cursor.execute(sql, (today,))
        total = cursor.fetchone()
        clear()
        total_amount = float(total[0]) if total and total[0] is not None else 0.0
        print("Today's Collection Report")
        print("-" * 60)
        print("Date :", today)
        print("Total collection :", f"{total_amount:.2f}")
        prompt_anykey()
    except mysql.connector.Error as e:
        print("DB error:", e)
        prompt_anykey()
    finally:
        if conn:
            conn.close()


def report_monthly_collection():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        # ask for month & year
        year = to_int(input("Enter Year (YYYY) :").strip(), None)
        month = to_int(input("Enter Month (1-12) :").strip(), None)
        if year is None or month is None or not (1 <= month <= 12):
            print("Invalid year/month.")
            prompt_anykey()
            return
        start = date(year, month, 1)
        if month == 12:
            end = date(year + 1, 1, 1)
        else:
            end = date(year, month + 1, 1)
        sql = "SELECT SUM(amount) FROM bill WHERE bill_date >= %s AND bill_date < %s;"
        cursor.execute(sql, (start, end))
        total = cursor.fetchone()
        total_amount = float(total[0]) if total and total[0] is not None else 0.0
        clear()
        print(f"Monthly Collection for {year}-{month:02d}")
        print("-" * 60)
        print("Total collection :", f"{total_amount:.2f}")
        prompt_anykey()
    except mysql.connector.Error as e:
        print("DB error:", e)
        prompt_anykey()
    finally:
        if conn:
            conn.close()


def report_menu():
    while True:
        clear()
        print("Report Menu")
        print("\n1.  Room Status")
        print("\n2.  Booking Status")
        print("\n3.  Today's Collection")
        print("\n4.  Monthly Collection")
        print("\n5.  Back to Main Menu")
        print("\n\n")
        choice = to_int(input("Enter your choice ...: "), 0)
        if choice == 1:
            report_room_status()
        elif choice == 2:
            report_booking_status()
        elif choice == 3:
            report_todays_collection()
        elif choice == 4:
            report_monthly_collection()
        elif choice == 5:
            break
        else:
            print("Invalid choice.")
            prompt_anykey()


# ---------------------------
# Misc
# ---------------------------
def change_room_status():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        clear()
        room_no = input("Enter Room No :").strip()
        status = input("Enter current status(Renovation/modification ) :").strip()
        if room_no == "" or status == "":
            print("Both room no and status are required.")
            prompt_anykey()
            return
        try:
            cursor.execute("UPDATE rooms SET status = %s WHERE room_no = %s;", (status, room_no))
            conn.commit()
            print("\nRoom Status Updated")
        except mysql.connector.Error as e:
            print("Failed to update:", e)
        prompt_anykey()
    finally:
        if conn:
            conn.close()


# ---------------------------
# Main menu
# ---------------------------
def main_menu():
    while True:
        clear()
        print(" H O T E L   M A N A G E M E N T   S Y S T E M ")
        print("*" * 120)
        print("\n1.   Add New Room")
        print("\n2.   Add Customer")
        print("\n3.   Modify Room Information")
        print("\n4.   Modify Customer Information")
        print("\n5.   Room Booking")
        print("\n6.   Bill Generation")
        print("\n7.   Search Database")
        print("\n8.   Report Menu")
        print("\n9.   Settings")
        print("\n10.  Close application")
        print("\n\n")
        choice = to_int(input("Enter your choice ...: "), None)
        if choice is None:
            print("Invalid input. Please enter a number.")
            prompt_anykey()
            continue

        if choice == 1:
            add_room()
        elif choice == 2:
            add_customer()
        elif choice == 3:
            modify_room()
        elif choice == 4:
            modify_customer()
        elif choice == 5:
            room_booking()
        elif choice == 6:
            bill_generation()
        elif choice == 7:
            search_menu()
        elif choice == 8:
            report_menu()
        elif choice == 9:
            system_settings()
        elif choice == 10:
            print("Exiting application...")
            break
        else:
            print("Invalid choice.")
            prompt_anykey()


# ---------------------------
# Settings change helper
# ---------------------------
def system_settings():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        clear()
        print(" Change System Settings ")
        print("*" * 120)
        print("1.   Hotel Name")
        print("2.   Hotel Address")
        print("3.   Phone Number(s)")
        print("4.   Email ID")
        print("5.   Current GST Rate")
        print("6.   Current Service Rate")

        choice = to_int(input("Enter your choice :"), None)
        if choice is None or choice not in range(1, 7):
            print("Invalid selection.")
            prompt_anykey()
            return

        mapping = {
            1: "hotel_name",
            2: "address",
            3: "phone",
            4: "email",
            5: "gst",
            6: "st"
        }
        field_name = mapping[choice]
        value = input("Enter new value :").strip()
        if value == "":
            print("Value required.")
            prompt_anykey()
            return

        # If numeric for gst/st, ensure numeric
        if field_name in ("gst", "st"):
            val_num = to_float(value)
            if val_num is None:
                print("Invalid numeric value.")
                prompt_anykey()
                return
            value_to_save = str(val_num)
        else:
            value_to_save = value

        try:
            cursor.execute("UPDATE setting SET value = %s WHERE field_name = %s;", (value_to_save, field_name))
            conn.commit()
            print("\nRecord Updated .............")
            # update in-memory globals if needed
            settings()
        except mysql.connector.Error as e:
            print("Update failed:", e)
        prompt_anykey()
    finally:
        if conn:
            conn.close()


# ---------------------------
# Entry point
# ---------------------------
if __name__ == "__main__":
    try:
        settings()  # load initial settings
        main_menu()
    except KeyboardInterrupt:
        print("\nInterrupted by user. Exiting.")
        sys.exit(0)
