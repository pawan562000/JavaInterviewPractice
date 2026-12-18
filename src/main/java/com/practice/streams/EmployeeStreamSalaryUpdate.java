package com.practice.streams;

import java.util.*;
import java.util.stream.Collectors;
public class EmployeeStreamSalaryUpdate
{
    public static void main(String[] pawan)
    {
       List<Employee> list = new ArrayList<>();
       
    list.add(new Employee(1,"pawan",200000));
    list.add(new Employee(2,"shubham",100000));
    list.add(new Employee(3,"Akash",500000));
    
    Iterator itr = list.iterator();
    while(itr.hasNext())
    {
        Employee ee = (Employee)itr.next();
        System.out.println(ee.getName());
    }
    list.forEach((a)->
    {
        System.out.println(a.getName());
    });
    
 list.stream()
    .filter(a->a.getId()%2==0)
    .forEach((a)-> System.out.println(a.getSalary()+" "+ a.getName()));
    
     List<Employee> ll =  list.stream()
    .filter(a->a.getSalary()>100000)
     .map((a)->
     {
     a.setSalary(a.getSalary()+500);
     return a;
     }
     )
     .collect(Collectors.toList());
     
      System.out.println(ll);
     ll.forEach((a)-> System.out.println(a.getSalary()));
    }

    static class Employee
    {
        private int id;
        private String name;
        private long salary;


        Employee(int id,String name,long salary)
        {
            this.id=id;
            this.name=name;
            this.salary=salary;
        }

        public void setId(int id)
        {
            this.id=id;
        }
        public int getId()
        {
            return id;
        }

         public void setName(String name)
        {
            this.name=name;
        }
        public String getName()
        {
            return name;
        }

         public void setSalary(long salary)
        {
            this.salary=salary;
        }
        public long getSalary()
        {
            return salary;
        }

        public String toString()
        {
            return "["+id +", "+ name +", " +salary+"]";
        }
    }
}
