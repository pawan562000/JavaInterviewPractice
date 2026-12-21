package com.practice.solidPrinciples.OpenClose;

public class PayPalPayment implements Payment {

    @Override
    public void pay() {
        System.out.println("PayPal payment");
    }
}
