package com.practice.solidPrinciples.OpenClose;

public class CardPayment implements Payment {

    @Override
    public void pay() {
        System.out.println("Card payment");
    }
}
