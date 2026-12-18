package com.practice.streams;

import java.util.*;

public class StreamApi {

    public static void main(String[] args)
    {

        List<Employee> list = new ArrayList<>();

        list.add(new Employee(1,"Pawan",400000));
        list.add(new Employee(2,"Rahul",800000));
        list.add(new Employee(3,"Aman",900000));

        list.stream().forEach(a->System.out.println(a.getName()));
    }

}
