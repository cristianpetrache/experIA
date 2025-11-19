
package com.example.aonde;

import java.util.ArrayList;
import java.util.List;

public class InterviewerService {
    private List<Interviewer> interviewers = new ArrayList<>();

    public void createInterviewer(String name, String email, String password) {
        interviewers.add(new Interviewer(name, email, password));
    }

    public Interviewer findInterviewerByEmail(String email) {
        for (Interviewer interviewer : interviewers) {
            if (interviewer.getEmail().equals(email)) {
                return interviewer;
            }
        }
        return null;
    }
}
