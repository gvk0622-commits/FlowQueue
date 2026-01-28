import 'dart:async';
import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;

void main() {
  runApp(const FlowQueueApp());
}

class FlowQueueApp extends StatelessWidget {
  const FlowQueueApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      home: const DashboardPage(),
    );
  }
}

class DashboardPage extends StatefulWidget {
  const DashboardPage({super.key});

  @override
  State<DashboardPage> createState() => _DashboardPageState();
}

class _DashboardPageState extends State<DashboardPage> {
  final TextEditingController taskNameController = TextEditingController();

  String selectedPriority = "HIGH";
  String taskId = "-";
  String status = "-";
  bool loading = false;

  Timer? pollingTimer;

  final String baseUrl = "http://localhost:8000";

  // ---------------- SUBMIT TASK ----------------
  Future<void> submitTask() async {
    if (taskNameController.text.isEmpty) return;

    setState(() {
      loading = true;
      status = "QUEUED";
    });

    final response = await http.post(
      Uri.parse("$baseUrl/tasks/"),
      headers: {"Content-Type": "application/json"},
      body: jsonEncode({
        "name": taskNameController.text,
        "priority": selectedPriority,
        "payload": {},
        "max_retries": 3
      }),
    );

    final data = jsonDecode(response.body);

    setState(() {
      taskId = data["task_id"];
    });

    startPolling();
  }

  // ---------------- POLL STATUS ----------------
  void startPolling() {
    pollingTimer?.cancel();

    pollingTimer = Timer.periodic(
      const Duration(seconds: 2),
      (_) async {
        final response =
            await http.get(Uri.parse("$baseUrl/tasks/$taskId"));

        if (response.statusCode == 200) {
          final data = jsonDecode(response.body);

          setState(() {
            status = data["status"];
          });

          if (status == "COMPLETED" || status == "FAILED") {
            pollingTimer?.cancel();
            setState(() {
              loading = false;
            });
          }
        }
      },
    );
  }

  // ---------------- UI ----------------
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Padding(
        padding: const EdgeInsets.all(30),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              "🚀 FlowQueue Dashboard",
              style: TextStyle(fontSize: 26, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 30),

            TextField(
              controller: taskNameController,
              decoration: const InputDecoration(
                labelText: "Task Name",
                border: OutlineInputBorder(),
              ),
            ),
            const SizedBox(height: 15),

            DropdownButtonFormField<String>(
              initialValue: selectedPriority,
              decoration: const InputDecoration(
                labelText: "Priority",
                border: OutlineInputBorder(),
              ),
              items: const [
                DropdownMenuItem(value: "HIGH", child: Text("HIGH")),
                DropdownMenuItem(value: "MEDIUM", child: Text("MEDIUM")),
                DropdownMenuItem(value: "LOW", child: Text("LOW")),
              ],
              onChanged: (value) {
                setState(() {
                  selectedPriority = value!;
                });
              },
            ),

            const SizedBox(height: 20),

            ElevatedButton(
              onPressed: loading ? null : submitTask,
              child: const Text("Submit Task"),
            ),

            const SizedBox(height: 30),

            const Text(
              "Task Info",
              style: TextStyle(fontSize: 20, fontWeight: FontWeight.w600),
            ),

            const SizedBox(height: 10),
            Text("Task ID: $taskId"),
            const SizedBox(height: 8),

            Text(
              "Status: $status",
              style: TextStyle(
                fontSize: 18,
                fontWeight: FontWeight.bold,
                color: status == "COMPLETED"
                    ? Colors.green
                    : status == "FAILED"
                        ? Colors.red
                        : Colors.orange,
              ),
            ),
          ],
        ),
      ),
    );
  }

  @override
  void dispose() {
    pollingTimer?.cancel();
    super.dispose();
  }
}
