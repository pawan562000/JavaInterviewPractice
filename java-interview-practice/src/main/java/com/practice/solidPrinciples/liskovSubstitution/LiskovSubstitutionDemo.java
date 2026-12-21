package com.practice.solidPrinciples.liskovSubstitution;

public class LiskovSubstitutionDemo {

    public static void main(String[] args) {
        Bird sparrowAsBird = new Sparrow();
        Bird penguin = new Penguin();

        sparrowAsBird.eat();
        penguin.eat();

        FlyingBird flyingSparrow = new Sparrow();
        flyingSparrow.fly();
    }
}
