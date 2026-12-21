package com.practice.solidPrinciples.liskovSubstitution;

public class Penguin implements Bird {

    @Override
    public void eat() {
        System.out.println("Penguin eating");
    }
}
