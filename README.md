# PA1 Chat Application Test Suite

This repository contains a comprehensive test suite for the PA1 Chat Application. The tests ensure the correct functionality of the client and server components of the application, with an emphasis on modularity, maintainability, and adherence to coding standards.

---

## Test Files

### 1. **`BasicTest.py`**

- The base class for all tests.
- Provides utilities for setting up the environment, handling messages, and verifying results.

### 2. **`SingleClientTest.py`**

- Tests the behavior of the application with a single client connected.
- Verifies:
  - Message sending
  - User list requests
  - Disconnections.

### 3. **`MultipleClientsTest.py`**

- Evaluates performance with multiple simultaneous clients.
- Ensures:
  - Correct message routing.
  - Server handling of multiple connections.

### 4. **`FileSharingTest.py`**

- Tests file-sharing functionality.
- Verifies:
  - File transmission between clients.
  - Server handling of file transfers.

### 5. **`ErrorHandlingTest.py`**

- Evaluates application behavior in error scenarios.
- Checks:
  - Invalid user input.
  - Username conflicts.
  - Server-full conditions.

---

## Running the Tests

### **Quick Start**

To run all tests:

```bash
python3 TestChatApp.py
```

### **Options**

- **`--client`**: Path to the client implementation. Default is `client.py`.
- **`--server`**: Path to the server implementation. Default is `server.py`.
- **`--port`**: Port number for the server. Defaults to a random port between 2000-65500.
- **`--test`**: Specify tests to run (e.g., `SingleClient`, `MultipleClients`).
- **`--verbose`**: Enables verbose output for detailed logs.
- **`--help`**: Displays help information.

#### **Examples**

Run specific tests:

```bash
python3 TestChatApp.py --client client.py --server server.py --test SingleClient MultipleClients
```

Enable verbose mode:

```bash
python3 TestChatApp.py --verbose
```

---

## Clearing OutputsEach test deletes previous output files by default. If needed, manually clear outputs:

```bash
python3 -c "from TestChatApp import delete_with_rm_rf; delete_with_rm_rf()"
# or 
rm -rf ./client_* ./test_* ./*_test_* ./server_out*
```

---

## Code Quality Check

### Overview

**`ReviewCodeQuality.py`** ensures the code adheres to standards of:

- **Maintainability**
- **Modularity**
- **Cyclomatic Complexity**
- **Comments Documentation**

It evaluates files using tools like **Radon** and **Pylint**, scoring them on various metrics.

### Metrics and Scoring

1. **Maintainability Index (MI)**

   - Scored using Radon:
     - Grade A/B: **1 point**
     - Grade C: **0.75 points**
     - Grade D: **0.5 points**
     - Grade E: **0.25 points**
     - Grade F: **0.1 points**
2. **Cyclomatic Complexity (CC)**

   - Graded by Radon:
     - Grade A/B: **1 point**
     - Grade C: **0.75 points**
     - Grade D: **0.5 points**
     - Grade E: **0.25 points**
     - Grade F: **0.1 points**
3. **Pylint Score**

   - Scaled to **2.5 points**:
     - 8–10: **2.5 points**
     - 7–7.9: **2 points**
     - 5–6.9: **1.5 points**
     - 3–4.9: **1 point**
     - Below 3: **0.5 points**
4. **Comments Ratio**

   - Based on percentage of comments in the code:
     - ≥15%: **0.5 points**
     - 10–14.9%: **0.45 points**
     - 5–9.9%: **0.35 points**
     - 2–4.9%: **0.25 points**
     - <2%: **0.1 points**

---

### Running Code Quality Checks

```bash
python3 ReviewCodeQuality.py <file_paths>
```

#### Example

```bash
python3 ReviewCodeQuality.py client.py server.py
```

### Output Example

```bash
Processing: client.py
Results for client.py:
  Modularity: 1/1
  Cyclomatic Complexity: 1/1
  Pylint Rating: 2/2.5
  Comments Ratio: 0.45/0.5
  Final Score: 4.95/5

Processing: server.py
Results for server.py:
  Modularity: 0.75/1
  Cyclomatic Complexity: 0.75/1
  Pylint Rating: 1.5/2.5
  Comments Ratio: 0.35/0.5
  Final Score: 3.35/5

Average Score for 2 file(s): 4.15/5
```

---

## Docker Setup

A **Dockerfile** is included for consistent testing. Use the following steps:

1. **Build and Run Container**:

   ```bash
   docker compose run --rm netcen-spring-2025
   # or
   docker-compose run --rm netcen-spring-2025
   ```

   **What this command does**:

   - **`run`**: Executes the `netcen-spring-2025` service defined in the `docker-compose.yml` file as a temporary, one-off container.
   - **`--rm`**: Automatically removes the container after the task completes, ensuring no leftover containers clutter the system.
   - This command starts the container and runs the service or command specified for `netcen-spring-2025` in `docker-compose.yml`.
2. **Access Code**:

   - Code is mounted at `/home/netcen_pa1` inside the container. This allows you to access and work with your files directly within the container.

## Dependencies

Ensure the following dependencies are installed. These are also frozen into `requirements.txt` in `Code` folder.

- Python 3.10+
- `radon`, `pylint`

Install dependencies:

```bash
pip install radon pylint

pip install -r requirements.txt
```

For documentation:

- [Radon Documentation](https://radon.readthedocs.io/en/latest/)
- [Pylint Documentation](https://pylint.readthedocs.io/en/stable/user_guide/)
