package com.practice.solidPrinciples.OpenClose;

public class PaymentService {

    public void processPayment(Payment payment) {
        payment.pay();
    }
}
