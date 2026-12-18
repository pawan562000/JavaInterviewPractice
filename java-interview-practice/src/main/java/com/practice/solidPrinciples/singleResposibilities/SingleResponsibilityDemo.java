package com.practice.solidPrinciples.singleResposibilities;

public class SingleResponsibilityDemo {

    public static void main(String[] args) {
        UserService userService = new UserService();
        UserRepository userRepository = new UserRepository();
        EmailService emailService = new EmailService();

        userService.createUser();
        userRepository.saveUser();
        emailService.sendEmail();
    }
}
