package com.practice.collections;

import java.util.HashMap;

public class HashOverrideTest {

    public static void main(String[] args) {
        Employee e1 = new Employee(1, "pawan1", 1000);
        Employee e2 = new Employee(1, "pawan", 1000);

        HashMap<Employee, String> map = new HashMap<>();
        map.put(e1, "A");
        map.put(e2, "B");

        System.out.print(map.size());
        System.out.print(map);

    }

}
