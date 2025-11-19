
package com.example.aonde;

public class Main {
    public static void main(String[] args) {
        InterviewerService interviewerService = new InterviewerService();
        interviewerService.createInterviewer("John Doe", "john.doe@example.com", "password123");

        // Simulate login
        System.out.println("Logging in with correct credentials...");
        Interviewer interviewer = interviewerService.findInterviewerByEmail("john.doe@example.com");
        if (interviewer != null) {
            System.out.println("Login successful! Welcome, " + interviewer.getName());
        } else {
            System.out.println("Login failed!");
        }

        System.out.println("\nLogging in with incorrect credentials...");
        interviewer = interviewerService.findInterviewerByEmail("jane.doe@example.com");
        if (interviewer != null) {
            System.out.println("Login successful! Welcome, " + interviewer.getName());
        } else {
            System.out.println("Login failed!");
        }
    }
}
