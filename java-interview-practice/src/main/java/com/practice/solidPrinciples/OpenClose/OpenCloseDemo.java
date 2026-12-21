package com.practice.solidPrinciples.OpenClose;

public class OpenCloseDemo {

    public static void main(String[] args) {
        PaymentService paymentService = new PaymentService();

        paymentService.processPayment(new UPIPayment());
        paymentService.processPayment(new CardPayment());
        paymentService.processPayment(new PayPalPayment());
    }
}
