"""
Author: <Dharwyn Ivor Olpindo>
Assignment: #2
Description: Port Scanner — A tool that scans a target machine for open network ports
"""

# TODO: Import the required modules (Step ii)
# socket, threading, sqlite3, os, platform, datetime
import socket 
import threading 
import sqlite3
import os
import platform
import datetime

# TODO: Print Python version and OS name (Step iii)
print ("Python Version:", platform.python_version())
print ("OS Name:", os.name)

# TODO: Create the common_ports dictionary (Step iv)
# Add a 1-line comment above it explaining what it stores

# This dictionary stores common port numbers and their associated service names
common_ports = {
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP",
    53: "DNS",
    80: "HTTP",
    110: "POP3",
    143: "IMAP",
    443: "HTTPS",
    3306: "MySQL",
    3389: "RDP",
    8080: "HTTP-Alt"
}

# TODO: Create the NetworkTool parent class (Step v)
# - Constructor: takes target, stores as private self.__target
# - @property getter for target
# - @target.setter with empty string validation
# - Destructor: prints "NetworkTool instance destroyed"
class NetworkTool:
    def __init__(self, target):
        self.__target = target

# Q3: What is the benefit of using @property and @target.setter?

# Using @property and @target.setter gives controlled access to the private 
# target attribute instead of allowing it to be changed directly. This lets 
# the program validate values before storing them, such as rejecting an emp string. 
# It helps protect the object's data and keeps the class more reliable.

    @property
    def target(self):
        return self.__target
    
    @target.setter
    def target(self, value):
        if value == "":
            print("Error: Target cannot be empty")
        else:
            self.__target = value
    
    def __del__(self):
        print("NetworkTool instance destroyed")

# Q1: How does PortScanner reuse code from NetworkTool?

# PortScanner reuses code from NetworkTool by inheriting its target attribute 
# and the getter and setter methods instead of rewriting them. For example, 
# PortScanner calls super()._init_(target) so the parent class handles storing 
# the target value. This reduces duplicate code and makes the child class easier to maintain.

# TODO: Create the PortScanner child class that inherits from NetworkTool (Step vi)
# - Constructor: call super().__init__(target), initialize self.scan_results = [], self.lock = threading.Lock()
# - Destructor: print "PortScanner instance destroyed", call super().__del__()

class PortScanner(NetworkTool):
    def __init__(self, target):
        super().__init__(target)
        self.scan_results = []
        self.lock = threading.Lock()
    
    def __del__(self):
        print("PortScanner instance destroyed")
        super().__del__()

# - scan_port(self, port):
# Q4: What would happen without try-except here?

# Without try-except, a socket error on an unreachable machine could stop 
# the whole program and cause it to crash. Instead of continuing the scan, 
# Python would show an error traceback. The try-ecept block makes the 
# scanner more stable by handling network-related errors safely. 
  
    def scan_port(self, port):
        sock = None

#     - try-except with socket operations
#     - Create socket, set timeout, connect_ex
#     - Determine Open/Closed status
#     - Look up service name from common_ports (use "Unknown" if not found)
#     - Acquire lock, append (port, status, service_name) tuple, release lock
#     - Close socket in finally block
#     - Catch socket.error, print error message

        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex((self.target, port))

            if result == 0:
                status = "Open"
            else:
                status = "Closed"
                
            service_name = common_ports.get(port, "Unknown")

            with self.lock:
                self.scan_results.append((port, status, service_name))

        except socket.error as e:
            print(f"Error on port {port}: {e}")

        finally:
            if sock:
                sock.close()

# - get_open_ports(self):
#     - Use list comprehension to return only "Open" results

    def get_open_ports(self):
        return [(port, status, service) for port, status, service in self.scan_results if status == "Open"]
    
# Q2: Why do we use threading instead of scanning one port at a time?

# We use threading so multiple ports can be scanned at the same time instead 
# of waiting for one scan to finish before starting the next. This makes the 
# program much faster, especially when ports are close or take time to respond.
# If 1024 ports were scanned one at a time, the program would take much longer.

# - scan_range(self, start_port, end_port):
#     - Create threads list
#     - Create Thread for each port targeting scan_port
#     - Start all threads (one loop)
#     - Join all threads (separate loop)

    def scan_range(self, start_port, end_port):
        threads = []
        for port in range(start_port, end_port + 1):
            thread = threading.Thread(target=self.scan_port, args=(port,))
            threads.append(thread)
        
        for thread in threads:
            thread.start()

        for thread in threads:
            thread.join()

# TODO: Create save_results(target, results) function (Step vii)
# - Connect to scan_history.db
# - CREATE TABLE IF NOT EXISTS scans (id, target, port, status, service, scan_date)
# - INSERT each result with datetime.datetime.now()
# - Commit, close
# - Wrap in try-except for sqlite3.Error

def save_results(target, results):
    conn = None
    try:
        conn = sqlite3.connect("scan_history.db")
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                target TEXT,
                port INTEGER,
                status TEXT,
                service TEXT,
                scan_date TEXT
            )
            """)
        
        for port, status, service in results:
            cursor.execute(
                "INSERT INTO scans (target, port, status, service, scan_date) VALUES (?, ?, ?, ?, ?)", (target, port, status, service, str(datetime.datetime.now())))
        
        conn.commit()

    except sqlite3.Error as e:
        print("Database error:", e)

    finally:
        if conn:
            conn.close()

# TODO: Create load_past_scans() function (Step viii)
# - Connect to scan_history.db
# - SELECT all from scans
# - Print each row in readable format
# - Handle missing table/db: print "No past scans found."
# - Close connection

def load_past_scans():
    conn = None
    try:
        if not os.path.exists("scan_history.db"):
            print("No past scans found.")
            return
        conn = sqlite3.connect("scan_history.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM scans")
        rows = cursor.fetchall()

        if not rows:
            print("No past scans found.")
        else: 
            for row in rows:
                print(f"[{row[5]}] {row[1]} : Port {row[2]} ({row[4]}) - {row[3]}")
    except sqlite3.Error:
        print("No past scans found.")
    finally:
        if conn:
            conn.close()

# ============================================================
# MAIN PROGRAM
# ============================================================
if __name__ == "__main__":
    # TODO: Get user input with try-except (Step ix)
    # - Target IP (default "127.0.0.1" if empty)
    # - Start port (1-1024)
    # - End port (1-1024, >= start port)
    # - Catch ValueError: "Invalid input. Please enter a valid integer."
    # - Range check: "Port must be between 1 and 1024."

    try:
        target = input("Enter target IP address (default 127.0.0.1): ").strip()
        if target == "":
            target = "127.0.0.1"

        start_port = int(input("Enter start port (1-1024): "))
        end_port = int(input("Enter end port (1-1024): "))

        if not (1 <= start_port <= 1024 and 1 <= end_port <= 1024):
            print("Port must be between 1 and 1024.")
            exit()

        if end_port < start_port:
            print("End port must be greater than or equal to start port.")
            exit()

    except ValueError:
        print("Invalid input. Please enter a valid integer.")
        exit()

    # TODO: After valid input (Step x)
    # - Create PortScanner object
    # - Print "Scanning {target} from port {start} to {end}..."
    # - Call scan_range()
    # - Call get_open_ports() and print results
    # - Print total open ports found
    # - Call save_results()
    # - Ask "Would you like to see past scan history? (yes/no): "
    # - If "yes", call load_past_scans()
    scanner = PortScanner(target)

    print(f"Scanning {target} from port {start_port} to {end_port}...")

    scanner.scan_range(start_port, end_port)

    open_ports = scanner.get_open_ports()

    print(f"\n--- Scan Results for {target} ---")
    for port, status, service in open_ports:
        print(f"Port: {port}: {status} ({service})")

    print(f"\nTotal open ports found: {len(open_ports)}")

    save_results(target, scanner.scan_results)

    choice = input("Would you like to see past scan history? (yes/no): ").strip().lower()
    if choice == "yes":
        load_past_scans()

# Q5: New Feature Proposal

# One additional feature I would add is a port risk classifier that lavels each 
# open port as high, medium, or low risk. It could use a nested if-statement to 
# check whether a port belongs to a high-risk group, then a medium-risk group, 
# and otherwise mark it as low risk. Diagram: See diagram_101468069.png in the repository root. 
