package com.practice.solidPrinciples.OpenClose;

public class UPIPayment implements Payment {

    @Override
    public void pay() {
        System.out.println("UPI payment");
    }
}
