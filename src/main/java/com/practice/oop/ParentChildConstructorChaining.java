package com.practice.oop;

class Parent {

    Parent (){
        this("Constructor");
        System.out.println("Parent class Default Constructor");
    }

    Parent (String s){
        System.out.println("Parent Class Param  "+s);
    }
}

public class ParentChildConstructorChaining extends Parent {

    ParentChildConstructorChaining (){
        super("Constructor");
        System.out.println("Child Class Default Constructor");
    }

    ParentChildConstructorChaining (String s){
        System.out.println("Child Class Param Constructor "+s);
    }

    public static void main(String[] args) {
        ParentChildConstructorChaining obj = new ParentChildConstructorChaining();
    }
	


}